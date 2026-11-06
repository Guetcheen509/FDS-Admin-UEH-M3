export { ApiError, apiGet, apiPatch, apiPost } from './http'
export { getApiHealth, toApiHealth } from './health'
export type { ApiHealth } from './health'
export {
  changeRequestStatus,
  getDocumentTypes,
  getMyRequests,
  getRequest,
  getRequests,
  getStudyYears,
  submitRequest,
  toDocumentType,
  toRequestDetail,
  toRequestSummary,
  toSubmittedRequest,
} from './requests'
export type {
  DocumentType,
  RequestDetail,
  RequestSummary,
  StatusChange,
  SubmitRequestInput,
  SubmittedRequest,
} from './requests'
