query "admin/catalog" verb=POST {
 api_group = "Codeboxd"
 auth = "user"
 input {
  text external_source filters=trim|min:1|max:40
  text external_id? filters=trim|max:100
  enum media_type { values = ["movie", "series", "anime", "book"] }
  text title filters=trim|min:1|max:500
  text description? filters=max:20000
  text cover_url? filters=trim|max:1000
  int year?
  json details?
 }
 stack {
    function.run "Security/require_current_session" {
      input = {user_id: $auth.id, extras: $auth.extras, allow_reset: false}
    }

  db.get user {
   field_name = "id"
   field_value = $auth.id
   output = ["id", "role", "account_status"]
  } as $actor
  precondition ($actor != null && $actor.role == "admin" && $actor.account_status == "active") {
   error_type = "accessdenied"
   error = "OperaÃ§Ã£o nÃ£o permitida."
  }
  api.lambda {
   code = "const i = $input; const manual = i.external_source === 'manual' && !String(i.external_id || '').trim() && String(i.title || '').trim().length > 0; const external = (i.external_source === 'tmdb' && ['movie','series'].includes(i.media_type) && /^[0-9]+$/.test(i.external_id || '')) || (['jikan','kitsu'].includes(i.external_source) && i.media_type === 'anime' && /^[0-9]+$/.test(i.external_id || '')) || (i.external_source === 'openlibrary' && i.media_type === 'book' && /^OL[0-9]+W$/.test(i.external_id || '')); if ((!manual && !external) || (i.year != null && (i.year < 1800 || i.year > 2200))) return false; if (!i.cover_url) return true; try { const u = new URL(i.cover_url); if (u.protocol !== 'https:' || !u.hostname || u.username || u.password || u.search || u.hash) return false; if (!manual) return true; const p = new RegExp('^/' + $env.CLOUDINARY_CLOUD_NAME + '/image/upload/v[1-9][0-9]*/codeboxd/manual-covers/u' + $auth.id + '/[a-f0-9]{32}\\.(png|jpg|jpeg|gif|webp)$'); return u.hostname === 'res.cloudinary.com' && p.test(u.pathname); } catch { return false; }"
  } as $valid_media
  precondition ($valid_media) {
   error_type = "inputerror"
   error = "Identidade externa, ano ou URL invalida."
  }
  security.create_uuid as $manual_uuid
  var $key { value = $input.external_source ~ ":" ~ $input.media_type ~ ":" ~ $input.external_id }
  var $stored_source { value = $input.external_source }
  var $stored_external_id { value = $input.external_id }
  conditional {
   if ($input.external_source == "manual") {
    var.update $key { value = "manual:" ~ $input.media_type ~ ":" ~ $manual_uuid }
    var.update $stored_source { value = null }
    var.update $stored_external_id { value = null }
   }
  }
  db.get media {
   field_name = "identity_key"
   field_value = $key
  } as $existing
  api.lambda {
   code = "const i = $input; const mal = String((i.details || {})['MyAnimeList ID'] || ''); return i.external_source === 'kitsu' && /^[0-9]+$/.test(mal) ? 'jikan:anime:' + mal : i.external_source === 'manual' ? 'manual:' + i.media_type + ':' + $var.manual_uuid : i.external_source + ':' + i.media_type + ':' + i.external_id;"
  } as $legacy_key
  db.get media {
   field_name = "identity_key"
   field_value = $legacy_key
  } as $legacy_existing
  conditional {
   if ($existing != null) {
    var $result { value = {success: true, created: false, item: $existing} }
   }
   else {
    conditional {
     if ($legacy_existing != null) {
      var $result { value = {success: true, created: false, item: $legacy_existing} }
     }
     else {
      db.add media {
       data = {identity_key: $key, external_source: $stored_source, external_id: $stored_external_id, media_type: $input.media_type, title: $input.title, description: $input.description, cover_url: $input.cover_url, year: $input.year, details: $input.details}
      } as $created
      var $result { value = {success: true, created: true, item: $created} }
     }
    }
   }
  }
 }
 response = $result
 guid = "d70jOc3ICgBnQ-ub2n-PP8eSEuI"
}
