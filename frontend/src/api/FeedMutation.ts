import type { AxiosResponse } from "axios";
import { useAppFlowStore } from "../pinia/StateRepository";

export function invalidateFeedOnSuccess<T extends { code?: number }>(
	request: Promise<AxiosResponse<T>>,
	successCode: number,
) {
	return request.then(response => {
		if (response.data?.code === successCode) useAppFlowStore().invalidateFeed();
		return response;
	});
}
