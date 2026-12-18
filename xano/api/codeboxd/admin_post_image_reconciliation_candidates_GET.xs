query "admin/post-image-reconciliation-candidates" verb=GET {
  api_group = "Codeboxd"
  auth = "user"

  input {
    int per_page?=10 filters=min:1|max:10
  }

  stack {
    function.run "Security/require_current_session" {
      input = {user_id: $auth.id, extras: $auth.extras, allow_reset: false}
    }

    db.get user {
      field_name = "id"
      field_value = $auth.id
      output = ["id", "account_status", "role"]
    } as $actor

    precondition ($actor != null && $actor.account_status == "active" && $actor.role == "admin") {
      error_type = "accessdenied"
      error = "Acesso administrativo não permitido."
    }

    // Filtros de data não rodam dentro de `where`; o corte é calculado antes.
    var $cutoff { value = now|add_secs_to_timestamp:-86400 }

    db.query post_image_asset {
      where = ($db.post_image_asset.state == "reconciliation_required" || $db.post_image_asset.state == "cleanup_claimed") && $db.post_image_asset.updated_at <= $cutoff
      sort = {post_image_asset.updated_at: "asc", post_image_asset.id: "asc"}
      return = {type: "list", paging: {page: 1, per_page: $input.per_page, metadata: false}}
    } as $candidates

    var $records { value = [] }
    var $record { value = null }
    foreach ($candidates) {
      each as $asset {
        db.query post {
          where = $db.post.image_asset_record_id == $asset.id
          return = {type: "count"}
        } as $references

        conditional {
          if ($references == 0) {
            var.update $record {
              value = {
                id: $asset.id
                user_id: $asset.user_id
                post_id: $asset.post_id
                operation: $asset.operation
                state: $asset.state
                cleanup_kind: "reconciliation"
                cloud: $asset.cloud
                public_id: $asset.public_id
                asset_id: $asset.asset_id
                version: $asset.version
                format: $asset.format
                bytes: $asset.bytes
                width: $asset.width
                height: $asset.height
                updated_at: $asset.updated_at
                reference_count: $references
              }
            }

            var.update $records { value = $records|push:$record }
          }
        }
      }
    }
  }

  response = {contract_version: 1, fetched_at: now, records: $records}
  guid = "CBPostImageReconciliationCandidates20261130"
}
