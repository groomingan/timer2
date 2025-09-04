export async function apiRequest(url, method='POST', data=null) {
    const token = localStorage.getItem('access_token');
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json',
            'Authorization': 'Bearer ' + token
        }
    };
    if (data) options.body = JSON.stringify(data);

    let resp = await fetch(url, options);
    if (!resp.ok){
        let msg = `Error: ${resp.status}`;
        try{
            msg = (await resp.json().detail || msg)
        }catch {}
        throw new Error(msg);
    };
    return await resp.json();

}