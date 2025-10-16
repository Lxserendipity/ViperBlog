import { useAppFlowStore, useGlobalUserInfoStore, useMsgBoxStore } from "./StateRepository";

export const useStores = () => ({
    MBox: useMsgBoxStore(),
    GUInfo: useGlobalUserInfoStore(),
    AppFlow: useAppFlowStore()
})