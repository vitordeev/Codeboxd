query "reports" verb=POST {
  api_group = "Codeboxd"
  auth = "user"

  input {
    enum target_type { values = ["message", "post", "comment", "profile", "media", "review"] }
    text target_id filters=trim|min:1|max:120
    enum reason { values = ["spam", "harassment", "inappropriate", "other"] }
    text description filters=trim|min:1|max:2000
    json target_snapshot?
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
    // Limite contra abuso (corrigir-achados-auditoria-seguranca). Filtros de data não funcionam no where.
    var $rate_window_start { value = now|add_secs_to_timestamp:-60 }
    db.query report {
      where = $db.report.reporter_user_id == $auth.id && $db.report.created_at > $rate_window_start
      return = {type: "count"}
    } as $recent_reports
    precondition ($recent_reports < 5) {
      error_type = "toomanyrequests"
      error = "Limite de 5 denúncias por minuto atingido. Aguarde até 60 segundos e tente novamente."
    }

    var $numeric_target_id {
      value = $input.target_id|to_int
    }

    conditional {
      if ($input.target_type == "message") {
        // Snapshot montado no servidor a partir do registro persistido: a
        // mensagem denunciada (com a foto, se houver) e até 5 anteriores da mesma conversa. O
        // target_snapshot enviado pelo cliente é ignorado.
        precondition ($numeric_target_id > 0) {
          error_type = "inputerror"
          error = "Identificador de mensagem inválido."
        }
        db.get private_message {
          field_name = "id"
          field_value = $numeric_target_id
          output = ["id", "conversation_id", "sender_id", "body", "image_url", "created_at"]
        } as $target
        precondition ($target != null) {
          error_type = "notfound"
          error = "Mensagem não encontrada."
        }
        db.get conversation {
          field_name = "id"
          field_value = $target.conversation_id
          output = ["id", "user_low_id", "user_high_id"]
        } as $target_conversation
        // Mesma resposta para mensagem inexistente e fora do alcance da sessão.
        precondition ($target_conversation != null && ($target_conversation.user_low_id == $auth.id || $target_conversation.user_high_id == $auth.id)) {
          error_type = "notfound"
          error = "Mensagem não encontrada."
        }
        precondition ($target.sender_id != $auth.id) {
          error_type = "inputerror"
          error = "Você não pode denunciar a própria mensagem."
        }
        db.query private_message {
          where = $db.private_message.conversation_id == $target.conversation_id && ($db.private_message.created_at < $target.created_at || ($db.private_message.created_at == $target.created_at && $db.private_message.id < $target.id))
          sort = {private_message.created_at: "desc", private_message.id: "desc"}
          output = ["id", "sender_id", "body", "image_url", "created_at"]
          return = {type: "list", paging: {page: 1, per_page: 5, metadata: false}}
        } as $previous_messages
        api.lambda {
          code = "const pick = m => ({id: m.id, sender_id: m.sender_id, body: String(m.body || '').slice(0, 2000), image_url: String(m.image_url || '').slice(0, 500), created_at: m.created_at}); const previous = (Array.isArray($var.previous_messages) ? $var.previous_messages : []).slice(0, 5).map(pick).reverse(); return {conversation_id: $var.target.conversation_id, participants: [$var.target_conversation.user_low_id, $var.target_conversation.user_high_id], message: pick($var.target), previous: previous};"
        } as $safe_snapshot
      }
      else {
        conditional {
          if ($input.target_type == "post") {
            precondition ($numeric_target_id > 0) {
              error_type = "inputerror"
              error = "Identificador de publicação inválido."
            }
            db.get post {
              field_name = "id"
              field_value = $numeric_target_id
              output = ["id", "user_id", "body", "spoiler", "created_at"]
            } as $target
            precondition ($target != null) {
              error_type = "notfound"
              error = "Publicação não encontrada."
            }
            var $safe_snapshot {
              value = {body: $target.body, spoiler: $target.spoiler, created_at: $target.created_at}
            }
          }
          else {
            conditional {
              if ($input.target_type == "comment") {
                precondition ($numeric_target_id > 0) {
                  error_type = "inputerror"
                  error = "Identificador de comentário inválido."
                }
                db.get comment {
                  field_name = "id"
                  field_value = $numeric_target_id
                  output = ["id", "user_id", "post_id", "body", "created_at"]
                } as $target
                precondition ($target != null) {
                  error_type = "notfound"
                  error = "Comentário não encontrado."
                }
                var $safe_snapshot {
                  value = {body: $target.body, post_id: $target.post_id, created_at: $target.created_at}
                }
              }
              else {
                conditional {
                  if ($input.target_type == "profile") {
                    precondition ($numeric_target_id > 0) {
                      error_type = "inputerror"
                      error = "Identificador de perfil inválido."
                    }
                    db.get profile {
                      field_name = "user_id"
                      field_value = $numeric_target_id
                      output = ["user_id", "username", "display_name", "bio"]
                    } as $target
                    precondition ($target != null) {
                      error_type = "notfound"
                      error = "Perfil não encontrado."
                    }
                    var $safe_snapshot {
                      value = {username: $target.username, display_name: $target.display_name, bio: $target.bio}
                    }
                  }
                  else {
                    conditional {
                      if ($input.target_type == "review") {
                        precondition ($numeric_target_id > 0) {
                          error_type = "inputerror"
                          error = "Identificador de avaliação inválido."
                        }
                        db.get user_media_interaction {
                          field_name = "id"
                          field_value = $numeric_target_id
                          output = ["id", "user_id", "media_id", "rating", "review", "spoiler"]
                        } as $target
                        precondition ($target != null && $target.user_id != $auth.id && (($target.rating != null && $target.rating > 0) || ($target.review != null && $target.review != ""))) {
                          error_type = "notfound"
                          error = "Avaliação não encontrada ou não pode ser denunciada."
                        }
                        var $safe_snapshot {
                          value = {media_id: $target.media_id, rating: $target.rating, review: $target.review, spoiler: $target.spoiler}
                        }
                      }
                      else {
                        precondition ($numeric_target_id > 0) {
                          error_type = "inputerror"
                          error = "Identificador de obra inválido."
                        }
                        db.get media {
                          field_name = "id"
                          field_value = $numeric_target_id
                          output = ["id", "media_type", "title", "year"]
                        } as $target
                        precondition ($target != null) {
                          error_type = "notfound"
                          error = "Obra não encontrada."
                        }
                        var $safe_snapshot {
                          value = {media_type: $target.media_type, title: $target.title, year: $target.year}
                        }
                      }
                    }
                  }
                }
              }
            }
          }
        }
      }
    }

    db.add report {
      data = {
        reporter_user_id: $auth.id
        target_type: $input.target_type
        target_id: $input.target_id
        reason: $input.reason
        description: $input.description
        target_snapshot: $safe_snapshot
        status: "pending"
      }
    } as $created
  }

  response = {id: $created.id, status: $created.status}
  guid = "3iZ1eGhUhEAS3aPjJNCKzfX95F0"
}
