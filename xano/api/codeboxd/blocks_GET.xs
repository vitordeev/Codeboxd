// IDs dos membros que a sessão atual bloqueou. Nunca revela quem bloqueou a sessão.
query "blocks" verb=GET {
  api_group = "Codeboxd"
  auth = "user"

  input {
  }

  stack {
    function.run "Security/require_current_session" {
      input = {user_id: $auth.id, extras: $auth.extras, allow_reset: false}
    }

    db.get user {
      field_name = "id"
      field_value = $auth.id
      output = ["id", "account_status"]
    } as $actor

    precondition ($actor != null && $actor.account_status != "disabled") {
      error_type = "accessdenied"
      error = "Operação não permitida."
    }

    db.query user_block {
      where = $db.user_block.blocker_id == $auth.id
      output = ["blocked_id"]
      return = {type: "list"}
    } as $rows

    api.lambda {
      code = "const rows = Array.isArray($var.rows) ? $var.rows : []; return rows.map(r => r.blocked_id).filter(id => Number.isInteger(id) && id > 0);"
    } as $blocked_ids
  }

  response = {blocked_ids: $blocked_ids}
  guid = "CBBlocksList20261218"
}
