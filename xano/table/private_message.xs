// Mensagem de texto de uma conversa privada. identity_key =
// "<conversation_id>:<sender_id>:<operation_key>" torna o envio idempotente.
table private_message {
  auth = false
  schema {
    int id
    timestamp created_at?=now
    int conversation_id { table = "conversation" }
    int sender_id { table = "user" }
    text body filters=min:1|max:2000
    text operation_key filters=trim|min:16|max:64
    text identity_key filters=trim|min:5|max:160
  }
  index = [
    {type: "primary", field: [{name: "id"}]}
    {type: "btree|unique", field: [{name: "identity_key", op: "asc"}]}
    {type: "btree", field: [{name: "conversation_id", op: "asc"}, {name: "created_at", op: "desc"}, {name: "id", op: "desc"}]}
    {type: "btree", field: [{name: "sender_id", op: "asc"}, {name: "created_at", op: "desc"}]}
  ]
  guid = "CBPrivateMessageTable20261218"
}
