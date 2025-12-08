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
100109  用户名已使用  409 Conflict
100110  邮箱已使用  409 Conflict

200101	文章标题为空	400 Bad Request
200102	文章内容过长	413 Payload Too Large
200100  文章不存在   404 Not Found
200101  文章创建失败   500 Internal Server Error
200102  文章修改失败   500 Internal Server Error
200103  文章删除失败   500 Internal Server Error
200200  文章获取成功 200
200201  文章创建成功 200
200202  文章修改成功 200
200203  文章删除成功 200

300101	评论内容为空	400 Bad Request

400101	权限不足	403 Forbidden
400102  数据已存在 409 Conflict
400201  查询成功 200 OK
400202  创建操作成功 200 OK
400203  获取数据成功  200 OK
400204  修改操作成功  200 OK


500101	数据库连接失败	500 Internal Server Error
500102	未知系统错误	500 Internal Server Error
500103	数据库未知错误	500 Internal Server Error

600101  验证码比对错误 400 Bad Request
600102  参数错误 400 Bad Request
600201  验证码验证成功 200 OK
600202  验证码发送成功 200 OK

700200  上传成功 200
700201  获取成功 200
700100  参数缺失 400
700101  上传失败 505


Token权限(auth_level)
匿名访问	    Anonymous	0       未登录，仅限公开资源
普通用户	    User	    1       登录用户，基本操作
验证用户	    Verified	5       通过邮箱/手机验证，可执行安全操作
提升权限	    Elevated	10       二次验证后，允许敏感操作
管理员	    Admin	    50       拥有系统管理权限
根管理员      Root        100       完全管理



GET	    读取资源	        获取单个或多个资源的信息，不修改数据
POST	创建资源	        向服务器提交数据，创建新的资源
PUT	    更新资源	        替换整个资源内容（幂等），适合完整更新
PATCH	部分更新	        修改资源的部分字段（非幂等），适合局部更新
DELETE	删除资源	        删除指定资源
OPTIONS	获取支持的方法	    返回服务器支持的 HTTP 方法（用于 CORS）
HEAD	获取资源头部信息	类似 GET，但不返回 body，常用于检查资源是否存在


这辈子不要去拦截OPTIONS


HomePage responseData:


PostType
PostList
morePostList
