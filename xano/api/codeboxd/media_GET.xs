query "media" verb=GET {
 api_group = "Codeboxd"
 input {
text identity_key?="" filters=trim
text search?="" filters=trim|max:200
int page?=1 filters=min:1
int per_page?=100 filters=min:1|max:100

 }
 stack {
api.lambda {
 code = "const terms = String($input.search || '').trim().split(/\\s+/).filter(Boolean); const token = terms.sort((a, b) => b.length - a.length)[0] || ''; return token.replace(/[\\\\%_]/g, '\\\\$&');"
} as $search_literal

db.query media {
 where = $db.media.moderation_hidden != true && ($input.identity_key == "" || $db.media.identity_key == $input.identity_key) && ($input.search == "" || $db.media.title includes $search_literal)
 sort = {media.id: "asc"}
 return = {type: "list", paging: {page: $input.page, per_page: $input.per_page, metadata: false}}
} as $rows
 }
 response = $rows
 guid = "aZXoHM0FsqNrgoEWCGAFZJDnvoE"
}
