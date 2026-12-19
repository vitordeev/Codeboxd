// Sobra do modelo inicial do Xano; o app não usa. Restrito a admin logado
// (corrigir-achados-auditoria-seguranca): antes era público e enviava e-mail para qualquer user_id.
query "message/send_welcome_email" verb=POST {
  api_group = "Authentication"
  auth = "user"

  input {
    // The ID of the user to send the welcome email to.
    int user_id
  }

  stack {
    function.run "Security/require_current_session" {
      input = {user_id: $auth.id, extras: $auth.extras, allow_reset: false}
    }
    // Checagem explícita como nas rotas admin do Codeboxd: o Quick Start/enforce_role
    // não recusou membro comum no teste publicado de 18/12/2026.
    db.get user {
      field_name = "id"
      field_value = $auth.id
      output = ["id", "role", "account_status"]
    } as $actor
    precondition ($actor != null && $actor.role == "admin" && $actor.account_status == "active") {
      error_type = "accessdenied"
      error = "Operação não permitida."
    }

    // Retrieve the user record for the given user ID.
    db.get user {
      field_name = "id"
      field_value = $input.user_id
    } as $user_record
  
    // Ensure the user record exists before proceeding.
    precondition ($user_record != null) {
      error_type = "notfound"
      error = "User not found."
    }
  
    // Set the subject line for the welcome email.
    var $email_subject {
      value = "Welcome to Our Service, " ~ $user_record.name ~ "!"
    }
  
    // Construct the HTML body of the welcome email.
    var $email_body {
      value = "<html><body><h1>Welcome, " ~ $user_record.name ~ "!</h1><p>Thank you for joining our service. We're excited to have you!</p><p>Best regards,<br>The Team</p></body></html>"
    }
  
    // Send welcome email
    util.send_email {
      service_provider = "xano"
      subject = $email_subject
      message = $email_body
    } as $send_email
  
    // Log welcome email sent for user
    function.run "Quick Start/log_event" {
      input = {
        user_id : $input.user_id
        action  : "welcome_email_sent"
        metadata: {}
      }
    } as $event_log
  }

  response = $send_email
  tags = ["xano:quick-start"]
  guid = "UcVPV6v-0lkYQis5wZiVPdO0jB0"
}