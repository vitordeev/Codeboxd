// Elegibilidade para conversar (política 1.1–1.3 de 17/12/2026): os dois
// membros precisam estar ativos e se seguir mutuamente. Não é possível
// conversar consigo mesmo.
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

    db.query user_follow {
      where = $db.user_follow.follower_id == $input.actor_id && $db.user_follow.followed_id == $input.other_id
      return = {type: "count"}
    } as $actor_follows

    db.query user_follow {
      where = $db.user_follow.follower_id == $input.other_id && $db.user_follow.followed_id == $input.actor_id
      return = {type: "count"}
    } as $other_follows

    api.lambda {
      code = "const exists = !!$var.other && $input.actor_id !== $input.other_id; const active = exists && $var.other.account_status !== 'disabled'; const mutual = $var.actor_follows > 0 && $var.other_follows > 0; let reason = ''; if (!exists) reason = 'not_found'; else if (!active) reason = 'disabled'; else if (!mutual) reason = 'not_mutual'; return {other_exists: exists, other_active: active, mutual: mutual, can_send: exists && active && mutual, reason: reason};"
    } as $result
  }
  response = $result
  guid = "CBMessagesEligibility20261218"
}
