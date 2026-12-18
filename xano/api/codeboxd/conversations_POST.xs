// Abre ou recupera a conversa privada com outro membro. A conversa existente
// é sempre devolvida aos participantes; criar uma nova exige elegibilidade.
query "conversations" verb=POST {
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
      error = "Você não pode conversar consigo mesmo."
    }

    function.run "Messages/eligibility" {
      input = {actor_id: $auth.id, other_id: $input.user_id}
    } as $eligibility

    precondition ($eligibility.other_exists) {
      error_type = "notfound"
      error = "Membro não encontrado."
    }

    var $actor_id { value = $auth.id }

    api.lambda {
      code = "const a = $var.actor_id, b = $input.user_id; const low = Math.min(a, b), high = Math.max(a, b); return {low: low, high: high, key: low + ':' + high};"
    } as $pair

    var $conversation { value = null }
    var $created_now { value = false }

    db.transaction {
      stack {
        // Serializa aberturas simultâneas da mesma dupla na conta de menor ID.
        db.get user {
          field_name = "id"
          field_value = $pair.low
          lock = true
          output = ["id"]
        } as $pair_lock

        db.query conversation {
          where = $db.conversation.pair_key == $pair.key
          return = {type: "single"}
        } as $existing

        conditional {
          if ($existing != null) {
            var.update $conversation { value = $existing }
          }
          else {
            precondition ($eligibility.other_active) {
              error_type = "accessdenied"
              error = "Esta conta está desativada."
            }
            // Bloqueio em qualquer sentido: mesma recusa genérica do seguir mútuo.
            precondition ($eligibility.blocked == false) {
              error_type = "accessdenied"
              error = "Vocês precisam se seguir mutuamente para conversar."
            }
            precondition ($eligibility.mutual) {
              error_type = "accessdenied"
              error = "Vocês precisam se seguir mutuamente para conversar."
            }
            db.add conversation {
              data = {user_low_id: $pair.low, user_high_id: $pair.high, pair_key: $pair.key, last_activity_at: now, last_message_id: 0, last_sender_id: 0, last_message_preview: ""}
            } as $created
            var.update $conversation { value = $created }
            var.update $created_now { value = true }
          }
        }
      }
    }
  }

  response = {id: $conversation.id, other_user_id: $input.user_id, created: $created_now, can_send: $eligibility.can_send}
  guid = "CBConversationsOpen20261218"
}
