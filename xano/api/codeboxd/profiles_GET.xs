query "profiles" verb=GET {
 api_group = "Codeboxd"
 input {
text? q? filters=trim|max:80
int page?=1 filters=min:1
int per_page?=100 filters=min:1|max:100

 }
 stack {
var $result { value = null }
// ocultar-contas-desativadas-comunidade: contas desativadas não aparecem para o público.
db.query user {
 where = $db.user.account_status == "disabled"
 output = ["id"]
 return = {type: "list"}
} as $disabled_rows
api.lambda {
 code = "const rows = Array.isArray($var.disabled_rows) ? $var.disabled_rows : []; return rows.map(r => r.id).filter(id => Number.isInteger(id) && id > 0);"
} as $disabled_ids
conditional {
 if ($input.q == null) {
db.query profile {
 sort = {profile.id: "asc"}
 return = {type: "list", paging: {page: $input.page, per_page: $input.per_page, metadata: false}}
} as $rows
api.lambda {
 code = "const rows = Array.isArray($var.rows) ? $var.rows : []; const hidden = new Set($var.disabled_ids); return rows.filter(r => !hidden.has(r.user_id));"
} as $visible_rows
var.update $result { value = $visible_rows }
 }
 else {
  api.lambda {
   code = "return $input.q.replace(/[\\\\%_]/g, '\\\\$&');"
  } as $literal
  api.lambda {
   code = "return Math.min($input.per_page, 50);"
  } as $limit
  db.query profile {
   where = $input.q == "" || $db.profile.username includes $literal || $db.profile.display_name includes $literal
   sort = {profile.id: "asc"}
   output = ["itemsTotal", "curPage", "nextPage", "items.user_id", "items.username", "items.display_name", "items.avatar_url"]
   return = {type: "list", paging: {page: $input.page, per_page: $limit, totals: true, metadata: true}}
  } as $found
  api.lambda {
   code = "const items = Array.isArray($var.found.items) ? $var.found.items : []; const hidden = new Set($var.disabled_ids); return items.filter(r => !hidden.has(r.user_id));"
  } as $visible_items
  api.lambda {
   code = "const items = Array.isArray($var.found.items) ? $var.found.items : []; return Math.max(0, ($var.found.itemsTotal ?? 0) - (items.length - $var.visible_items.length));"
  } as $visible_total
  var.update $result {
   value = {items: $visible_items, total: $visible_total, page: $found.curPage, next_page: $found.nextPage, per_page: $limit}
  }
 }
}
 }
 response = $result
 guid = "UgGkVqSec1JtB7reKdgaBw6U3Zo"
}
