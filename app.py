import streamlit as st
from urllib.parse import unquote, urlparse, parse_qs


def decode_sharepoint(url: str) -> str | None:
    parsed = urlparse(url)
    qs = parsed.query
    if "id=" in qs:
        query_params = parse_qs(parsed.query)
        if "id" in query_params and query_params["id"]:
            decoded_id = unquote(query_params["id"][0])
            marker = "/sites/"
            if marker in decoded_id:
                return "sites/" + decoded_id.split(marker, 1)[1]
    decoded_path = unquote(parsed.path)
    if "/sites/" in decoded_path:
        return decoded_path.split("/sites/", 1)[1]
    return None


def decode_lines(raw_text: str) -> list[tuple[str, str]]:
    results: list[tuple[str, str]] = []
    for line in raw_text.splitlines():
        url = line.strip()
        if not url:
            continue
        decoded = decode_sharepoint(url)
        results.append((url, decoded or ""))
    return results


st.set_page_config(page_title="SharePoint URL Decoder", page_icon=":link:")

st.title("SharePoint URL Decoder")
st.write("Paste one SharePoint URL per line and get the decoded path.")

example_urls = "\n".join(
    [
        "https://contoso.sharepoint.com/sites/marketing/Shared%20Documents/General/Project%20Plan.docx",
        "https://contoso.sharepoint.com/sites/marketing/Shared%20Documents/General/Project%20Plan.docx?id=%2Fsites%2Fmarketing%2FShared%20Documents%2FGeneral%2FProject%20Plan.docx&parent=%2Fsites%2Fmarketing%2FShared%20Documents%2FGeneral",
    ]
)

raw_input = st.text_area("URLs", value=example_urls, height=220)

if st.button("Decode"):
    decoded_rows = decode_lines(raw_input)
    if not decoded_rows:
        st.warning("No URLs found. Paste at least one URL.")
    else:
        st.subheader("Decoded paths")
        st.dataframe(
            [{"url": url, "decoded": decoded} for url, decoded in decoded_rows],
            use_container_width=True,
        )

        decoded_only = "\n".join(decoded for _, decoded in decoded_rows if decoded)
        st.download_button(
            label="Download decoded paths",
            data=decoded_only,
            file_name="decoded_paths.txt",
            mime="text/plain",
        )
