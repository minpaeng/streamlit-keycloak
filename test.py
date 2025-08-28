from urllib.parse import urlencode

import requests
import streamlit as st

# Set environment variables
CLIENT_ID = st.secrets["auth"]["keycloak"]["client_id"]
CLIENT_SECRET = st.secrets["auth"]["keycloak"]["client_secret"]
REDIRECT_URI = st.secrets['auth']['redirect_uri']
AUTHORIZE_URL = st.secrets["auth"]["keycloak"]["authorization_endpoint"]
TOKEN_URL = st.secrets["auth"]["keycloak"]["token_url"]

st.title("Manual OAuth Implementation")

# URL에서 authorization code 확인
auth_code = st.query_params.get('code')

if auth_code:
    # Authorization code가 있으면 access token으로 교환
    st.info(f"Authorization code received: Access token으로 교환 중...")
    print(auth_code)
    token_data = {
        'grant_type': 'authorization_code',
        'code': auth_code,  # query_params는 리스트로 반환됨
        'redirect_uri': REDIRECT_URI,
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET
    }

    try:
        response = requests.post(TOKEN_URL, data=token_data)
        if response.status_code == 200:
            token_info = response.json()
            st.success("Access token 획득 성공")
            st.json(token_info)

            # 세션에 저장
            st.session_state['access_token'] = token_info.get('access_token')
            st.session_state['refresh_token'] = token_info.get('refresh_token')

        else:
            st.error(f"Token 교환 실패: {response.text}")
    except Exception as e:
        st.error(f"오류 발생: {str(e)}")

elif 'access_token' in st.session_state:
    st.success("이미 로그인되어 있습니다")

    # 사용자 정보 표시 버튼
    if st.button("사용자 정보 가져오기"):
        headers = {"Authorization": f"Bearer {st.session_state['access_token']}"}
        user_response = requests.get(TOKEN_URL, headers=headers)

        if user_response.status_code == 200:
            st.json(user_response.json())
        else:
            st.error("사용자 정보를 가져올 수 없습니다.")

    # 로그아웃 버튼
    if st.button("로그아웃"):
        del st.session_state['access_token']
        if 'refresh_token' in st.session_state:
            del st.session_state['refresh_token']
        st.rerun()

else:
    # 로그인이 필요한 상태
    st.info("OAuth 인증이 필요합니다.")

    # 인증 URL 생성
    auth_params = {
        'response_type': 'code',
        'client_id': CLIENT_ID,
        'redirect_uri': REDIRECT_URI,
        'scope': 'openid email profile',  # 필요한 스코프 설정
        'state': 'random_state_string'  # CSRF 방지용
    }

    auth_url = f"{AUTHORIZE_URL}?{urlencode(auth_params)}"

    # 또는 버튼으로 표시
    if st.button("OAuth 로그인"):
        st.markdown(f'<meta http-equiv="refresh" content="0; url={auth_url}">',
                    unsafe_allow_html=True)

