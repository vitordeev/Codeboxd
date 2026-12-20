// Edit titulos record
query "titulos/{titulos_id}" verb=PATCH {
  api_group = "Titulos"
  auth = "user"

  input {
    int titulos_id? filters=min:1
    dblink {
      table = "titulos"
    }
  }

  stack {
    function.run "Security/require_current_session" {
      input = {user_id: $auth.id, extras: $auth.extras, allow_reset: false}
    }

    // Checagem explícita (proteger-rotas-legadas-titulos): o Quick Start/enforce_role
    // não recusou membro comum no teste publicado de 18/12/2026.
    db.get user {
      field_name = "id"
      field_value = $auth.id
      output = ["id", "role", "account_status"]
    } as $actor
    precondition ($actor != null && $actor.role == "admin" && $actor.account_status == "active") {
      error_type = "accessdenied"
      error = "Operação não permitida."
    }
    util.get_raw_input {
      encoding = "json"
      exclude_middleware = false
    } as $raw_input
  
    db.patch titulos {
      field_name = "id"
      field_value = $input.titulos_id
      data = `$input|pick:($raw_input|keys)`|filter_null|filter_empty_text
    } as $model
  }

  response = $model
  guid = "94DY-atWIycUYtO4B8OxPT8h3fU"
}