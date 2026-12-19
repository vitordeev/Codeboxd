query "posts" verb=POST {
 api_group = "Codeboxd"
 auth = "user"
 input {
text body filters=trim|min:1|max:5000
int media_id?=0
bool spoiler?=false
image image?
file image_upload?
int image_reservation_id?=0 filters=min:0
int image_version?=0 filters=min:0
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
db.query post {
  where = $db.post.user_id == $auth.id && $db.post.created_at > $rate_window_start
  return = {type: "count"}
} as $recent_posts
precondition ($recent_posts < 5) {
  error_type = "toomanyrequests"
  error = "Limite de 5 publicações por minuto atingido. Aguarde até 60 segundos e tente novamente."
}
conditional {
 if ($input.media_id > 0) {
db.get media {
 field_name = "id"
 field_value = $input.media_id
} as $media
precondition ($media != null && $media.moderation_hidden != true) {
  error_type = "notfound"
  error = "Registro não encontrado."
}
}}
precondition ($input.image_reservation_id == 0 || ($input.image == null && $input.image_upload == null && $input.image_version > 0)) {
 error_type = "inputerror"
 error = "Envio de imagem contraditório."
}
conditional {
 if ($input.image_reservation_id > 0) {
  function.run "PostImages/create_post" {
   input = {user_id: $auth.id, extras: $auth.extras, reservation_id: $input.image_reservation_id, version: $input.image_version, body: $input.body, media_id: $input.media_id, spoiler: $input.spoiler}
  } as $result
 }
 else {
conditional {
 if ($input.image_upload != null) {
storage.create_image {
 access = "public"
 value = $input.image_upload
 filename = ""
} as $post_image
 }
 else {
var $post_image { value = $input.image }
 }
}
db.add post {
 data = {user_id: $auth.id, media_id: $input.media_id, image: $post_image, body: $input.body, spoiler: $input.spoiler, updated_at: now}
} as $result
 }
}
 }
 response = $result
 guid = "pyzcTfQxoALUmuvA6thVWWqcda8"
}
