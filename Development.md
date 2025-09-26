区段	含义
1xxxx	用户模块
2xxxx	文章模块
3xxxx	评论模块
4xxxx	权限认证模块
5xxxx	系统级错误
📦 错误码示例表
错误码	描述	        建议 HTTP 状态码
100200	用户注册成功	200 OK
100201	用户登录成功	200 OK  
100202	用户登出成功	200 OK  
100100 
100101
100102	用户参数缺失	400 Bad Request
100103	用户已存在	409 Conflict
100104	用户未登录	401 Unauthorized
100105	Token 不存在、无效或过期	401 Unauthorized
100106	用户不存在	404 Not Found
100107  密码错误     400 Bad Request
100108  用户已登录  409 Conflict
200101	文章标题为空	400 Bad Request
200102	文章内容过长	413 Payload Too Large
300101	评论内容为空	400 Bad Request
400101	权限不足	403 Forbidden
500101	数据库连接失败	500 Internal Server Error
500102	未知系统错误	500 Internal Server Error
500103	数据库未知错误	500 Internal Server Error
