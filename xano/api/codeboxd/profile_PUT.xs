query "profile" verb=PUT {
 api_group = "Codeboxd"
 auth = "user"
 input {
text username filters=trim|lower|min:3|max:30
text display_name filters=trim|min:1|max:80
text bio? filters=trim|max:1000
text avatar_url? filters=trim|max:500
text banner_url? filters=trim|max:500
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
db.query profile {
 where = $db.profile.user_id == $auth.id
 return = {type: "single"}
} as $current_profile
api.lambda {
 code = "if (!/^[a-z0-9_]{3,30}$/.test($input.username)) return false; const c = $var.current_profile; const ok = (value, current, folder) => { if (!value || value === current) return true; try { const u = new URL(value); const p = new RegExp('^/' + $env.CLOUDINARY_CLOUD_NAME + '/image/upload/v[1-9][0-9]*/codeboxd/' + folder + '/u' + $auth.id + '/[a-f0-9]{32}\\.(png|jpg|jpeg|gif|webp)$'); return u.protocol === 'https:' && u.hostname === 'res.cloudinary.com' && !u.username && !u.password && !u.search && !u.hash && p.test(u.pathname); } catch { return false; } }; return ok($input.avatar_url, (c && c.avatar_url) || '', 'avatars') && ok($input.banner_url, (c && c.banner_url) || '', 'banners');"
} as $valid_profile
precondition ($valid_profile) {
 error_type = "inputerror"
 error = "Nome de usuario ou URL de foto/banner Cloudinary invalida."
}
db.query profile {
 where = $db.profile.username == $input.username
 return = {type: "single"}
} as $duplicate
precondition ($duplicate == null || $duplicate.user_id == $auth.id) {
  error_type = "inputerror"
  error = "Nome de usuário indisponível."
}
db.query user {
 where = $db.user.username == $input.username && $db.user.id != $auth.id
 return = {type: "single"}
} as $legacy
precondition ($legacy == null) {
  error_type = "inputerror"
  error = "Nome de usuário indisponível."
}
db.transaction {
 stack {
db.add_or_edit profile {
 field_name = "user_id"
 field_value = $auth.id
 data = {user_id: $auth.id, username: $input.username, display_name: $input.display_name, bio: $input.bio, avatar_url: $input.avatar_url, banner_url: $input.banner_url}
} as $result
db.edit user {
 field_name = "id"
 field_value = $auth.id
 data = {username: $input.username, name: $input.display_name}
} as $updated_user
 }
}
 }
 response = $result
 guid = "o13suNaroufjBeOUShNCayscUc4"
}
