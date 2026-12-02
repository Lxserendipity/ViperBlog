export interface UserInput {
	account?: string;
	username?: string;
	email?: string;
	password?: string;
	passwordAuth?: string;
	agreement?: boolean;
	confirmation?: boolean;
	bio?: string;
	nickname?: string;
	birthday?: string;
	locality?: string;
	avatarLink?: string;
	bannerLink?: string;
}
export interface ValidationError {
	msgType: string;
	Title: string;
	Text: string;
}
export function validateBirthday(birthday: string) {
	const isDate = /^\d{4}-\d{2}-\d{2}$/.test(birthday);
	if (!isDate) {
		return "生日格式不合法";
	} else if (
		isNaN(new Date(birthday).getTime()) ||
		new Date(birthday) > new Date() ||
		new Date(birthday) < new Date("1900-1-1")
	) {
		return "日期不合法，请正确填写生日日期";
	}
}
/**
 * 地区校验。
 *
 * 地区是从 CitySelect 组件里选出来的，前端不可能选出非法值，
 * 真正的权威校验在后端 DetailsInputCheck.validate_locality。
 * 这里保留函数签名以便将来扩展，同时做一次基本的格式检查
 * （原实现是空函数体，参数未被使用，在 noUnusedParameters 下直接编译报错）。
 */
export function validateLocality(locality: string) {
	if (!locality || locality.split(/\s+/).length !== 2) {
		return "地区格式不合法";
	}
}
export function validateBio(bio: string) {
	if (bio.length > 100 || bio.length < 1) {
		return "个性签名长度不合法，须在1-100字之间";
	}
}

export function validateNickname(nickname: string) {
	if (nickname.length > 15 || nickname.length < 3) {
		return "昵称长度应在3-15之间";
	}
}
export function validateEmail(email: string) {
	if (!email || email.trim() === "") {
		return "邮箱地址不能为空";
	}

	if (/\s/.test(email)) {
		return "邮箱地址不能包含空格";
	}

	const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
	if (!emailRegex.test(email)) {
		return "请输入有效的邮箱地址";
	}
	return null;
}

export const passwordHint = "密码须为 6–25 位，至少包含一个英文字母和一个数字，可使用下划线。";

export function validatePassword(password: string) {
	if (!password || password.trim() === "") {
		return "密码不能为空";
	}
	if (password.length > 25) {
		return "密码长度不能超过25位";
	}
	if (password.length < 6) {
		return "密码不能少于6位";
	}
	if (/[^a-zA-Z0-9_]/.test(password)) {
		return "密码只能使用英文字母、数字和下划线。";
	}
	const hasLetter = /[a-zA-Z]/.test(password);
	const hasNumber = /\d/.test(password);
	if (!hasLetter || !hasNumber) {
		return "密码必须同时包含字母和数字";
	}
	return null;
}

export function validateUsername(username: string) {
	if (!username || username.trim() === "") {
		return "用户名不能为空";
	}

	if (username.length < 3) {
		return "用户名至少需要3个字符";
	}
	if (username.length > 15) {
		return "用户名最多不能超过15个字符";
	}
	const validChars = /^[a-zA-Z0-9_]+$/;
	if (!validChars.test(username)) {
		return "用户名只能包含字母、数字和下划线，不能包含特殊字符或空格";
	}
	return null;
}

export function validateAccount(account: string) {
	console.log("validateAccount");
	if (!account || account.trim() === "") {
		return "登陆凭证不能为空,请输入用户名或邮箱地址";
	}
	if (/\s/.test(account)) {
		return "登陆凭证不能包含空格";
	}
	if (!validateEmail(account)) {
		return null;
	}
	if (!validateUsername(account)) {
		return null;
	}
	return "请输入正确的用户名或邮箱地址";
}

export function validateInput(input: UserInput): ValidationError | undefined {
	if (input.agreement != undefined && input.agreement == false) {
		return {
			msgType: "Warning",
			Title: "服务协议及隐私保护",
			Text: "为了更好地保护您的信息安全，请您阅读并同意《用户协议》和《隐私政策》",
		};
	}
	if (input.confirmation != undefined && input.confirmation == false) {
		return {
			msgType: "Warning",
			Title: "请确认信息",
			Text: "密码重置之后，您的原密码将不可用",
		};
	}

	if (input.account !== undefined) {
		const accountErrorInfo = validateAccount(input.account);
		if (accountErrorInfo) {
			return {
				msgType: "Warning",
				Title: "凭证格式错误",
				Text: accountErrorInfo,
			};
		}
	} else {
		if (input.email != undefined) {
			const emailErrorInfo = validateEmail(input.email);
			if (emailErrorInfo) {
				return {
					msgType: "Warning",
					Title: "邮箱格式错误",
					Text: emailErrorInfo,
				};
			}
		}
		if (input.username != undefined) {
			const usernameErrorInfo = validateUsername(input.username);
			if (usernameErrorInfo) {
				return {
					msgType: "Warning",
					Title: "用户名格式错误",
					Text: usernameErrorInfo,
				};
			}
		}
	}
	if (input.password != undefined) {
		const passwordErrorInfo = input.passwordAuth !== undefined
			? validatePassword(input.password)
			: (!input.password ? "请输入当前密码。" : null);
		if (passwordErrorInfo) {
			return {
				msgType: "Warning",
				Title: "密码格式错误",
				Text: passwordErrorInfo,
			};
		}
	}

	if (input.passwordAuth != undefined && input.password != input.passwordAuth) {
		return {
			msgType: "Warning",
			Title: "请检查您的密码",
			Text: "两次输入的密码不一致",
		};
	}

	if (input.nickname != undefined) {
		//敏感词、编号啥的都没整
		const nicknameErrorInfo = validateNickname(input.nickname);
		if (nicknameErrorInfo) {
			return {
				msgType: "Warning",
				Title: "输入格式错误",
				Text: nicknameErrorInfo,
			};
		}
	}
	if (input.birthday != undefined) {
		const birthdayErrorInfo = validateBirthday(input.birthday);
		if (birthdayErrorInfo) {
			return {
				msgType: "Warning",
				Title: "输入错误",
				Text: birthdayErrorInfo,
			};
		}
	}
	if (input.bio != undefined) {
		const bioErrorInfo = validateBio(input.bio);
		if (bioErrorInfo) {
			return {
				msgType: "Warning",
				Title: "输入格式错误",
				Text: bioErrorInfo,
			};
		}
	}
	// return undefined;
}
