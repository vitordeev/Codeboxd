// Signup and retrieve an authentication token
query "auth/signup" verb=POST {
  api_group = "Authentication"

  input {
    text name filters=trim|min:1|max:80
    text username filters=trim|lower|min:3|max:30
    email email filters=trim|lower
    text password filters=min:8
    bool terms_accepted
    text terms_version filters=trim|min:1|max:20
  }

  stack {
    // Aceite explícito dos Termos de Uso e da Política de Privacidade.
    precondition ($input.terms_accepted == true) {
      error_type = "inputerror"
      error = "É preciso aceitar os Termos de Uso e a Política de Privacidade."
    }

    api.lambda {
      code = "return /^[a-z0-9_]{3,30}$/.test($input.username);"
    } as $valid_username
  
    precondition ($valid_username) {
      error_type = "inputerror"
      error = "Nome de usuario invalido."
    }
  
    // Teto global: o cadastro chega pelo IP do Render, então não há limite por IP (corrigir-achados-auditoria-seguranca).
    var $rate_window_start { value = now|add_secs_to_timestamp:-60 }
    db.query user {
      where = $db.user.created_at > $rate_window_start
      return = {type: "count"}
    } as $recent_signups
    precondition ($recent_signups < 20) {
      error_type = "toomanyrequests"
      error = "Muitos cadastros neste momento. Aguarde um minuto e tente novamente."
    }

    db.query user {
      where = $db.user.email == $input.email || $db.user.username == $input.username
      return = {type: "single"}
    } as $existing
  
    precondition ($existing == null) {
      error_type = "inputerror"
      error = "E-mail ou nome de usuário indisponível."
    }
  
    db.query profile {
      where = $db.profile.username == $input.username
      return = {type: "single"}
    } as $existing_profile
  
    precondition ($existing_profile == null) {
      error_type = "inputerror"
      error = "Nome de usuário indisponível."
    }
  
    db.transaction {
      stack {
        db.add user {
          data = {
            name          : $input.name
            username      : $input.username
            email         : $input.email
            password      : $input.password
            role          : "member"
            account_status: "active"
            terms_version : $input.terms_version
            terms_accepted_at: now
          }
        } as $user
      
        db.add profile {
          data = {
            user_id     : $user.id
            username    : $input.username
            display_name: $input.name
            bio         : ""
            avatar_url  : ""
          }
        } as $profile

        function.run "Lists/ensure_default_list" {
          input = {user_id: $user.id, default_kind: "planned"}
        } as $watchlist

        function.run "Lists/ensure_default_list" {
          input = {user_id: $user.id, default_kind: "completed"}
        } as $completed_list

      }
    }
  
    api.lambda {
      code = "return $var.user.session_version ?? 0;"
    } as $session_version

    security.create_auth_token {
      table = "user"
      extras = {session_version: $session_version, purpose: "session"}
      expiration = 86400
      id = $user.id
    } as $authToken
  }

  response = {authToken: $authToken, user_id: $user.id}
  tags = ["xano:quick-start"]
  guid = "urY15kLDHVGb4vbbHON3_u2xqTk"
}
