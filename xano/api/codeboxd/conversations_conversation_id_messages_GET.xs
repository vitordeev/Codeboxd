// Histórico paginado de uma conversa, do mais recente para o mais antigo.
// Cursor (before_ts, before_id) desempata mensagens com o mesmo timestamp e
// precisa apontar para uma mensagem desta mesma conversa.
query "conversations/{conversation_id}/messages" verb=GET {
  api_group = "Codeboxd"
  auth = "user"

  input {
    int conversation_id filters=min:1
    int before_ts?=0 filters=min:0
    int before_id?=0 filters=min:0
    int per_page?=30 filters=min:1|max:50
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

    db.get conversation {
      field_name = "id"
      field_value = $input.conversation_id
    } as $conversation

    // Mesma resposta para conversa inexistente e alheia: não revela existência.
    precondition ($conversation != null && ($conversation.user_low_id == $auth.id || $conversation.user_high_id == $auth.id)) {
      error_type = "accessdenied"
      error = "Conversa indisponível."
    }

    precondition (($input.before_ts == 0 && $input.before_id == 0) || ($input.before_ts > 0 && $input.before_id > 0)) {
      error_type = "inputerror"
      error = "Cursor de histórico inválido."
    }

    conditional {
      if ($input.before_id > 0) {
        db.get private_message {
          field_name = "id"
          field_value = $input.before_id
          output = ["id", "conversation_id", "created_at"]
        } as $anchor

        precondition ($anchor != null && $anchor.conversation_id == $conversation.id && $anchor.created_at == $input.before_ts) {
          error_type = "inputerror"
          error = "Cursor de histórico inválido."
        }
      }
    }

    var $fetch_size { value = $input.per_page + 1 }

    db.query private_message {
      where = $db.private_message.conversation_id == $conversation.id && ($input.before_id == 0 || $db.private_message.created_at < $input.before_ts || ($db.private_message.created_at == $input.before_ts && $db.private_message.id < $input.before_id))
      sort = {private_message.created_at: "desc", private_message.id: "desc"}
      output = ["id", "conversation_id", "sender_id", "body", "image_url", "image_width", "image_height", "created_at"]
      return = {type: "list", paging: {page: 1, per_page: $fetch_size, metadata: false}}
    } as $rows

    api.lambda {
      code = "const rows = Array.isArray($var.rows) ? $var.rows : []; const size = $input.per_page; const items = rows.slice(0, size); const more = rows.length > size; const last = items.length ? items[items.length - 1] : null; return {items: items, has_more: more, next_before_ts: more && last ? last.created_at : 0, next_before_id: more && last ? last.id : 0};"
    } as $page

    var $actor_id { value = $auth.id }

    api.lambda {
      code = "return $var.conversation.user_low_id === $var.actor_id ? $var.conversation.user_high_id : $var.conversation.user_low_id;"
    } as $other_id

    function.run "Messages/eligibility" {
      input = {actor_id: $auth.id, other_id: $other_id}
    } as $eligibility

    db.get profile {
      field_name = "user_id"
      field_value = $other_id
      output = ["user_id", "username", "display_name", "avatar_url"]
    } as $other_profile

    api.lambda {
      code = "const p = $var.other_profile || {}; const e = $var.eligibility; const disabled = !e.other_active; return {id: $var.conversation.id, other_user_id: $var.other_id, other_status: disabled ? 'disabled' : 'active', other_display_name: disabled ? 'Conta desativada' : String(p.display_name || p.username || 'Membro'), other_username: disabled ? '' : String(p.username || ''), other_avatar_url: disabled ? '' : String(p.avatar_url || ''), can_send: e.can_send, blocked_reason: e.can_send ? '' : e.reason};"
    } as $header
  }

  response = {conversation: $header, items: $page.items, has_more: $page.has_more, next_before_ts: $page.next_before_ts, next_before_id: $page.next_before_id}
  guid = "CBConversationHistory20261218"
}
