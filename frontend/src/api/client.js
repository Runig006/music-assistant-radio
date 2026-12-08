//No answer at all from the API: no network, or the server is down
export const NO_CONNECTION_STATUS = 0;

export class ApiError extends Error {
    constructor(statusCode, detail) {
        super('API error ' + statusCode);
        this.statusCode = statusCode;
        //A string, or for a 422 the list of fields that fail
        this.detail = detail;
    }
}

export async function callApi(method, path, body) {
    const options = { method: method, headers: {} };
    if (body !== undefined) {
        options.headers['Content-Type'] = 'application/json';
        options.body = JSON.stringify(body);
    }
    let response;
    try {
        response = await fetch(path, options);
    } catch (error) {
        throw new ApiError(NO_CONNECTION_STATUS, error.message);
    }
    if (!response.ok) {
        throw await readApiError(response);
    }
    if (response.status === 204) {
        return null;
    }
    return await response.json();
}

async function readApiError(response) {
    //The API answers {status_code, detail}; a proxy in front of it may answer with a page of its own
    const contentType = response.headers.get('Content-Type');
    if (contentType === null || !contentType.startsWith('application/json')) {
        return new ApiError(response.status, response.statusText);
    }
    const content = await response.json();
    return new ApiError(content.status_code, content.detail);
}
