// Envia uma mensagem com texto, foto ou foto com legenda. O remetente vem da
// sessão; o texto é normalizado (\r\n -> \n, pontas aparadas) e pode ter até
// 2000 caracteres (vazio só quando há foto). A foto é opcional e só é aceita
// como URL Cloudinary do namespace codeboxd/messages/u{remetente}.
// A chave de operação torna a repetição idempotente: mesma chave, mesmo texto e
// mesma foto devolvem a mensagem já registrada; qualquer diferença é conflito.
query "conversations/{conversation_id}/messages" verb=POST {
  api_group = "Codeboxd"
  auth = "user"

  input {
    int conversation_id filters=min:1
    text body? filters=max:8000
    text operation_key filters=trim|min:16|max:64
    text image_url? filters=trim|max:500
    int image_width?=0 filters=min:0
    int image_height?=0 filters=min:0
  }

  stack {
    function.run "Security/require_current_session" {
      input = {user_id: $auth.id, extras: $auth.extras, allow_reset: false}
    }

    api.lambda {
      code = "const key = String($input.operation_key || ''); if (!/^[A-Za-z0-9_-]{16,64}$/.test(key)) return false; const raw = typeof $input.body === 'string' ? $input.body : ''; const text = raw.replace(/\\r\\n?/g, '\\n').trim(); const size = Array.from(text).length; const image = typeof $input.image_url === 'string' ? $input.image_url.trim() : ''; if (size > 2000 || (size < 1 && !image)) return false; if (image) { let ok = false; try { const u = new URL(image); const p = new RegExp('^/' + $env.CLOUDINARY_CLOUD_NAME + '/image/upload/v[1-9][0-9]*/codeboxd/messages/u' + $auth.id + '/[a-f0-9]{32}\\\\.(png|jpg|jpeg|gif|webp)$'); ok = image.length <= 500 && u.href === image && u.protocol === 'https:' && u.hostname === 'res.cloudinary.com' && !u.port && !u.username && !u.password && !u.search && !u.hash && p.test(u.pathname); } catch (e) { ok = false; } if (!ok) return false; } const dim = v => { const n = Number(v); return image && Number.isInteger(n) && n > 0 && n <= 20000 ? n : 0; }; const summary = text.replace(/\\s+/g, ' '); const preview = Array.from(image ? '📷 ' + (summary || 'Foto') : summary).slice(0, 140).join(''); return {body: text, image_url: image, image_width: dim($input.image_width), image_height: dim($input.image_height), preview: preview};"
    } as $normalized

    precondition ($normalized != false) {
      error_type = "inputerror"
      error = "Escreva até 2000 caracteres ou anexe uma foto válida."
    }

    var $result { value = null }
    var $replayed { value = false }
    var $actor_id { value = $auth.id }

    db.transaction {
      stack {
        // Ordem fixa de travas: remetente e depois conversa. Serializa envios
        // concorrentes do mesmo remetente (limite e idempotência) e da conversa.
        db.get user {
          field_name = "id"
          field_value = $auth.id
          lock = true
          output = ["id", "account_status"]
        } as $actor

        precondition ($actor != null && $actor.account_status != "disabled") {
          error_type = "accessdenied"
          error = "Operação não permitida."
        }

        db.get conversation {
          field_name = "id"
          field_value = $input.conversation_id
          lock = true
        } as $conversation

        precondition ($conversation != null && ($conversation.user_low_id == $auth.id || $conversation.user_high_id == $auth.id)) {
          error_type = "accessdenied"
          error = "Conversa indisponível."
        }

        var $identity_key { value = $conversation.id ~ ":" ~ $auth.id ~ ":" ~ $input.operation_key }

        db.query private_message {
          where = $db.private_message.identity_key == $identity_key
          return = {type: "single"}
        } as $existing

        conditional {
          if ($existing != null) {
            // Linhas antigas não têm imagem: null e "" contam como sem foto.
            api.lambda {
              code = "const e = $var.existing || {}; return String(e.body || '') === $var.normalized.body && String(e.image_url || '') === $var.normalized.image_url;"
            } as $same_operation

            precondition ($same_operation) {
              error_type = "inputerror"
              error = "Conflito: esta operação já foi usada com outro texto ou outra foto."
            }
            var.update $result { value = $existing }
            var.update $replayed { value = true }
          }
          else {
            api.lambda {
              code = "return $var.conversation.user_low_id === $var.actor_id ? $var.conversation.user_high_id : $var.conversation.user_low_id;"
            } as $other_id

            function.run "Messages/eligibility" {
              input = {actor_id: $auth.id, other_id: $other_id}
            } as $eligibility

            precondition ($eligibility.other_active) {
              error_type = "accessdenied"
              error = "Esta conta está desativada."
            }

            // Bloqueio em qualquer sentido: mesma recusa genérica do seguir mútuo.
            precondition ($eligibility.blocked == false) {
              error_type = "accessdenied"
              error = "Vocês precisam se seguir mutuamente para enviar mensagens."
            }

            precondition ($eligibility.mutual) {
              error_type = "accessdenied"
              error = "Vocês precisam se seguir mutuamente para enviar mensagens."
            }

            // Filtros de data não funcionam dentro do where: calcular antes.
            var $window_start { value = now|add_secs_to_timestamp:-60 }

            db.query private_message {
              where = $db.private_message.sender_id == $auth.id && $db.private_message.created_at > $window_start
              return = {type: "count"}
            } as $recent_sends

            precondition ($recent_sends < 20) {
              error_type = "toomanyrequests"
              error = "Limite de 20 mensagens por minuto atingido. Aguarde até 60 segundos e tente novamente."
            }

            db.add private_message {
              data = {conversation_id: $conversation.id, sender_id: $auth.id, body: $normalized.body, image_url: $normalized.image_url, image_width: $normalized.image_width, image_height: $normalized.image_height, operation_key: $input.operation_key, identity_key: $identity_key, created_at: now}
            } as $created

            db.edit conversation {
              field_name = "id"
              field_value = $conversation.id
              data = {last_activity_at: $created.created_at, last_message_id: $created.id, last_sender_id: $auth.id, last_message_preview: $normalized.preview}
            }

            var.update $result { value = $created }
          }
        }
      }
    }
  }

  response = {id: $result.id, conversation_id: $result.conversation_id, sender_id: $result.sender_id, body: $result.body, image_url: $result.image_url, image_width: $result.image_width, image_height: $result.image_height, created_at: $result.created_at, operation_key: $result.operation_key, replayed: $replayed}
  guid = "CBConversationSend20261218"
}
