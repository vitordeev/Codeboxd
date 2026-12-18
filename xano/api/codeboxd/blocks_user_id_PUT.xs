// Bloqueia outro membro (idempotente). Na mesma transação desfaz o seguir nos
// dois sentidos. As travas seguem a ordem fixa (menor ID, depois maior ID) e
// serializam com seguir (follows PUT trava a conta de quem segue).
query "blocks/{user_id}" verb=PUT {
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

    db.get user {
      field_name = "id"
      field_value = $input.user_id
      output = ["id"]
    } as $target

    precondition ($target != null) {
      error_type = "notfound"
      error = "Membro não encontrado."
    }

    var $actor_id { value = $auth.id }

    api.lambda {
      code = "const a = $var.actor_id, b = $input.user_id; return {low: Math.min(a, b), high: Math.max(a, b)};"
    } as $pair

    db.transaction {
      stack {
        db.get user {
          field_name = "id"
          field_value = $pair.low
          lock = true
          output = ["id"]
        } as $low_lock

        db.get user {
          field_name = "id"
          field_value = $pair.high
          lock = true
          output = ["id"]
        } as $high_lock

        db.query user_block {
          where = $db.user_block.blocker_id == $auth.id && $db.user_block.blocked_id == $input.user_id
          return = {type: "count"}
        } as $existing

        conditional {
          if ($existing == 0) {
            db.add user_block {
              data = {blocker_id: $auth.id, blocked_id: $input.user_id, created_at: now}
            }
          }
        }

        db.query user_follow {
          where = ($db.user_follow.follower_id == $auth.id && $db.user_follow.followed_id == $input.user_id) || ($db.user_follow.follower_id == $input.user_id && $db.user_follow.followed_id == $auth.id)
          return = {type: "list"}
        } as $connections

        foreach ($connections) {
          each as $connection {
            db.del user_follow {
              field_name = "id"
              field_value = $connection.id
            }
          }
        }
      }
    }
  }

  response = {blocker_id: $auth.id, blocked_id: $input.user_id, blocked: true}
  guid = "CBBlocksAdd20261218"
}
