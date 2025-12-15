export async function sha256Hex(message: string): Promise<string> {
	const encodeText = new TextEncoder();
	const data = encodeText.encode(message);
	const hashBuffer = await crypto.subtle.digest("SHA-256", data);
	const hashArray = Array.from(new Uint8Array(hashBuffer));
	const hashHex = hashArray.map((x) => x.toString(16).padStart(2, "0")).join("");
	return hashHex;
}
