query "admin/catalog/{id}" verb=PUT {
  api_group = "Codeboxd"
  auth = "user"

  input {
    int id
    text title filters=trim|min:1|max:500
    text description? filters=max:20000
    text cover_url? filters=trim|max:1000
    int? year? filters=min:1800|max:2200
  }

  stack {
    function.run "Security/require_current_session" {
      input = {user_id: $auth.id, extras: $auth.extras, allow_reset: false}
    }

    api.lambda {
      code = "if (!($input.cover_url || '')) return true; try { const u = new URL($input.cover_url); return u.protocol === 'https:' && !!u.hostname && !u.username && !u.password; } catch { return false; }"
    } as $valid_cover

    precondition ($valid_cover) {
      error_type = "inputerror"
      error = "A capa deve usar uma URL HTTPS válida."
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

    db.get media {
      field_name = "id"
      field_value = $input.id
      output = ["id", "identity_key", "external_source", "external_id", "media_type", "cover_url"]
    } as $existing

    api.lambda {
      code = "if (!$var.existing || !$var.existing.identity_key.startsWith('manual:') || !$input.cover_url || $input.cover_url === $var.existing.cover_url) return true; try { const u = new URL($input.cover_url); const p = new RegExp('^/' + $env.CLOUDINARY_CLOUD_NAME + '/image/upload/v[1-9][0-9]*/codeboxd/manual-covers/u' + $auth.id + '/[a-f0-9]{32}\\.(png|jpg|jpeg|gif|webp)$'); return u.protocol === 'https:' && u.hostname === 'res.cloudinary.com' && !u.username && !u.password && !u.search && !u.hash && p.test(u.pathname); } catch { return false; }"
    } as $valid_manual_cover

    precondition ($valid_manual_cover) {
      error_type = "inputerror"
      error = "Nova capa manual deve pertencer ao Cloudinary configurado."
    }

    precondition ($existing != null) {
      error_type = "notfound"
      error = "Obra não encontrada."
    }

    db.edit media {
      field_name = "id"
      field_value = $input.id
      data = {
        title: $input.title
        description: $input.description
        cover_url: $input.cover_url
        year: $input.year
      }
    } as $updated
  }

  response = {
    id: $updated.id
    title: $updated.title
    description: $updated.description
    cover_url: $updated.cover_url
    year: $updated.year
    media_type: $existing.media_type
  }
  guid = "Vx8MnAruE2ue8Zg1DqhEVCLw2mY"
}
