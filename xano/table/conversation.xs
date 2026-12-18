// Conversa privada entre exatamente dois membros. O par ordenado
// (user_low_id < user_high_id) e a chave pair_key garantem uma conversa por dupla.
table conversation {
  auth = false
  schema {
    int id
    timestamp created_at?=now
    int user_low_id { table = "user" }
    int user_high_id { table = "user" }
    text pair_key filters=trim|min:3|max:40
    timestamp last_activity_at?=now
    int last_message_id?=0 filters=min:0
    int last_sender_id?=0 filters=min:0
    text last_message_preview? filters=max:140
  }
  index = [
    {type: "primary", field: [{name: "id"}]}
    {type: "btree|unique", field: [{name: "pair_key", op: "asc"}]}
    {type: "btree|unique", field: [{name: "user_low_id", op: "asc"}, {name: "user_high_id", op: "asc"}]}
    {type: "btree", field: [{name: "user_low_id", op: "asc"}, {name: "last_activity_at", op: "desc"}, {name: "id", op: "desc"}]}
    {type: "btree", field: [{name: "user_high_id", op: "asc"}, {name: "last_activity_at", op: "desc"}, {name: "id", op: "desc"}]}
  ]
  guid = "CBConversationTable20261218"
}
