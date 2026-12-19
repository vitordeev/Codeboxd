query "comments" verb=POST {
 api_group = "Codeboxd"
 auth = "user"
 input {
int post_id
text body filters=trim|min:1|max:2000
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
db.get post {
 field_name = "id"
 field_value = $input.post_id
} as $record
precondition ($record != null) {
  error_type = "notfound"
  error = "Registro não encontrado."
}
// Limite contra abuso (corrigir-achados-auditoria-seguranca). Filtros de data não funcionam no where.
var $rate_window_start { value = now|add_secs_to_timestamp:-60 }
db.query comment {
  where = $db.comment.user_id == $auth.id && $db.comment.created_at > $rate_window_start
  return = {type: "count"}
} as $recent_comments
precondition ($recent_comments < 10) {
  error_type = "toomanyrequests"
  error = "Limite de 10 comentários por minuto atingido. Aguarde até 60 segundos e tente novamente."
}
db.add comment {
 data = {user_id: $auth.id, post_id: $input.post_id, body: $input.body, updated_at: now}
} as $result
 }
 response = $result
 guid = "MFYBXCn7QgDoViz_u7UzCUeqYUA"
}
