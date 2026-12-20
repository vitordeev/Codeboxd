// Add titulos record
query titulos verb=POST {
  api_group = "Titulos"
  auth = "user"

  input {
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
    db.add titulos {
      enforce_hidden_fields = false
      data = {
        created_at: $input.created_at
        nome      : $input.nome
        categoria : $input.categoria
        sinopse   : $input.sinopse
        ano       : $input.ano
        genero    : $input.genero
        status    : $input.status
        capa      : $input.capa
        updated_at: $input.updated_at
      }
    } as $model
  }

  response = $model
  guid = "Ti-cLy33B4PwDXWnz7a6YHZx_SA"
}