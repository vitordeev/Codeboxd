// Desfaz o bloqueio (idempotente). Não recria o seguir anterior.
query "blocks/{user_id}" verb=DELETE {
  api_group = "Codeboxd"
  auth = "user"

  input {
    int user_id filters=min:1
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

    precondition ($input.user_id != $auth.id) {
      error_type = "inputerror"
      error = "Você não pode bloquear a si mesmo."
    }

    db.transaction {
      stack {
        db.get user {
          field_name = "id"
          field_value = $auth.id
          lock = true
          output = ["id"]
        } as $actor_lock

        db.query user_block {
          where = $db.user_block.blocker_id == $auth.id && $db.user_block.blocked_id == $input.user_id
          return = {type: "list"}
        } as $blocks

        foreach ($blocks) {
          each as $block {
            db.del user_block {
              field_name = "id"
              field_value = $block.id
            }
          }
        }
      }
    }
  }

  response = {blocker_id: $auth.id, blocked_id: $input.user_id, blocked: false}
  guid = "CBBlocksRemove20261218"
}
