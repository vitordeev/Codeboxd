// Delete titulos record
query "titulos/{titulos_id}" verb=DELETE {
  api_group = "Titulos"
  auth = "user"

  input {
    int titulos_id? filters=min:1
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
    db.del titulos {
      field_name = "id"
      field_value = $input.titulos_id
    }
  }

  response = null
  guid = "oZz6F-zWZG0pIUJ9bAoK8egIGh4"
}