// Login and retrieve an authentication token
query "auth/login" verb=POST {
  api_group = "Authentication"

  input {
    email email? filters=trim|lower
    text password?
  }

  stack {
    var $login_ok { value = false }

    // Get the user record via email
    db.get user {
      field_name = "email"
      field_value = $input.email
      output = ["session_version", "id", "created_at", "name", "email", "password", "role", "account_status"]
    } as $user

    // E-mail inexistente não cria estado: $login_ok continua false.
    conditional {
      if ($user != null) {
        // Filtros de data não funcionam dentro do where: calcular antes.
        var $lock_until_on_fail { value = now|add_secs_to_timestamp:900 }

        db.transaction {
          stack {
            // Serializa as tentativas na linha da conta.
            db.edit user {
              field_name = "id"
              field_value = $user.id
              data = {updated_at: now}
            }
            db.get user {
              field_name = "id"
              field_value = $user.id
            } as $locked_user

            // Conta bloqueada: nem confere a senha; responde a mesma mensagem genérica.
            conditional {
              if ($locked_user.login_locked_until == null || $locked_user.login_locked_until <= now) {
                // Check that the password matches the hashed password
                security.check_password {
                  text_password = $input.password
                  hash_password = $locked_user.password
                } as $pass_result

                api.lambda {
                  code = "return ($var.locked_user.login_failed_attempts ?? 0) + 1;"
                } as $next_attempts

                conditional {
                  if ($pass_result) {
                    var.update $login_ok { value = true }
                    conditional {
                      if ($locked_user.login_failed_attempts > 0 || $locked_user.login_locked_until != null) {
                        db.edit user {
                          field_name = "id"
                          field_value = $user.id
                          data = {login_failed_attempts: 0, login_locked_until: null}
                        }
                      }
                    }
                  }
                  elseif ($next_attempts >= 5) {
                    // Quinta falha seguida: bloqueia por 15 minutos e zera o contador.
                    db.edit user {
                      field_name = "id"
                      field_value = $user.id
                      data = {login_failed_attempts: 0, login_locked_until: $lock_until_on_fail}
                    }
                    function.run "Quick Start/log_event" {
                      input = {user_id: $user.id, action: "login_locked", metadata: {}}
                    }
                  }
                  else {
                    db.edit user {
                      field_name = "id"
                      field_value = $user.id
                      data = {login_failed_attempts: $next_attempts}
                    }
                  }
                }
              }
            }
          }
        }
      }
    }

    // Fora do db.transaction para que as falhas gravadas não sejam desfeitas.
    precondition ($login_ok) {
      error_type = "accessdenied"
      error = "Invalid Credentials."
    }

    precondition ($user.account_status != "disabled") {
      error_type = "accessdenied"
      error = "Operação não permitida."
    }

    // Create an authentication token
    api.lambda {
      code = "return $var.user.session_version ?? 0;"
    } as $session_version

    security.create_auth_token {
      table = "user"
      extras = {session_version: $session_version, purpose: "session"}
      expiration = 86400
      id = $user.id
    } as $authToken

    // Create an event log for login
    function.run "Quick Start/log_event" {
      input = {user_id: $user.id, action: "login", metadata: {}}
    } as $event_log
  }

  response = {authToken: $authToken, user_id: $user.id}
  tags = ["xano:quick-start"]
  guid = "RPh7b_INf_frBVRqjsK_ihO577M"
}
