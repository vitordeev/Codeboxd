// Elegibilidade para conversar. Desde 18/12/2026 (corrigir-testes-colaborador-deploy)
// qualquer membro ativo pode conversar com outro membro ativo, sem exigir seguir
// mútuo; não é possível conversar consigo mesmo, e um bloqueio em qualquer
// sentido impede o envio. O motivo do bloqueio é genérico ('unavailable') para
// não revelar o bloqueio a quem foi bloqueado.
function "Messages/eligibility" {
  input {
    int actor_id filters=min:1
    int other_id filters=min:1
  }
  stack {
    db.get user {
      field_name = "id"
      field_value = $input.other_id
      output = ["id", "account_status"]
    } as $other

    db.query user_block {
      where = ($db.user_block.blocker_id == $input.actor_id && $db.user_block.blocked_id == $input.other_id) || ($db.user_block.blocker_id == $input.other_id && $db.user_block.blocked_id == $input.actor_id)
      return = {type: "count"}
    } as $blocks

    api.lambda {
      code = "const exists = !!$var.other && $input.actor_id !== $input.other_id; const active = exists && $var.other.account_status !== 'disabled'; const blocked = ($var.blocks || 0) > 0; let reason = ''; if (!exists) reason = 'not_found'; else if (!active) reason = 'disabled'; else if (blocked) reason = 'unavailable'; return {other_exists: exists, other_active: active, blocked: blocked, can_send: exists && active && !blocked, reason: reason};"
    } as $result
  }
  response = $result
  guid = "CBMessagesEligibility20261218"
}
