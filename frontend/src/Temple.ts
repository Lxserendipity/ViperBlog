// src/mock/userService.ts

interface User {
  id: number
  username: string
  email: string
  password: string
}

interface AuthResult {
  success: boolean
  user?: Omit<User, 'password'>
  error?: {
    field: 'email' | 'password'
    message: string
  }
}

// 模拟数据库
const users: User[] = [
  {
    id: 1,
    username: 'strong',
    email: 'strong@example.com',
    password: '123456'
  },
  {
    id: 2,
    username: 'alice',
    email: 'alice@example.com',
    password: 'password123'
  }
]

// 验证用户信息
export function verifyUser(email: string, password: string): AuthResult {
  const user = users.find(u => u.email === email)

  if (!user) {
    return {
      success: false,
      error: {
        field: 'email',
        message: '邮箱未注册'
      }
    }
  }

  if (user.password !== password) {
    return {
      success: false,
      error: {
        field: 'password',
        message: '密码错误'
      }
    }
  }

  return {
    success: true,
    user: {
      id: user.id,
      username: user.username,
      email: user.email
    }
  }
}