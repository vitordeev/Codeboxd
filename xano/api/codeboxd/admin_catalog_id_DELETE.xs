// Exclui obra pelo ID interno somente quando nao houver referencias.
query "admin/catalog/{id}" verb=DELETE {
  api_group = "Codeboxd"
  auth = "user"

  input {
    int id filters=min:1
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
      error = "Acesso administrativo nao permitido."
    }

    var $deleted_id { value = null }

    db.transaction {
      stack {
        db.get media {
          field_name = "id"
          field_value = $input.id
          lock = true
        } as $record

        precondition ($record != null) {
          error_type = "notfound"
          error = "Obra nao encontrada."
        }

        db.query user_media_interaction {
          where = $db.user_media_interaction.media_id == $record.id
          return = {type: "count"}
        } as $interaction_count

        db.query user_media_list_status {
          where = $db.user_media_list_status.media_id == $record.id
          return = {type: "count"}
        } as $status_count

        db.query user_list_item {
          where = $db.user_list_item.media_id == $record.id
          return = {type: "count"}
        } as $list_item_count

        db.query post {
          where = $db.post.media_id == $record.id
          return = {type: "count"}
        } as $post_count

        var $record_id_text { value = $record.id|to_text }

        db.query report {
          where = $db.report.target_type == "media" && $db.report.target_id == $record_id_text
          return = {type: "count"}
        } as $report_count

        precondition ($interaction_count == 0 && $status_count == 0 && $list_item_count == 0 && $post_count == 0 && $report_count == 0) {
          error_type = "inputerror"
          error = "A obra possui avaliacoes, listas, publicacoes ou reports vinculados e nao pode ser excluida."
        }

        db.del media {
          field_name = "id"
          field_value = $record.id
        }

        var.update $deleted_id { value = $record.id }
      }
    }
  }

  response = {success: true, id: $deleted_id}
}
