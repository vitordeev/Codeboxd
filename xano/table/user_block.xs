// Bloqueio entre membros (bloquear-membros-menu-perfil, 18/12/2026).
// Um registro por par ordenado (quem bloqueia, quem é bloqueado).
table user_block {
  auth = false
  schema {
    int id
    timestamp created_at?=now
    int blocker_id { table = "user" }
    int blocked_id { table = "user" }
  }
  index = [
    {type: "primary", field: [{name: "id"}]}
    {type: "btree|unique", field: [{name: "blocker_id", op: "asc"}, {name: "blocked_id", op: "asc"}]}
    {type: "btree", field: [{name: "blocker_id", op: "asc"}]}
    {type: "btree", field: [{name: "blocked_id", op: "asc"}]}
  ]
  guid = "CBUserBlockTable20261218"
}
