# 안드로이드 릴리스 서명 키 (V98부터)
암호화해 둔 파일. 암호는 저장소에 두지 않음 (소유자가 따로 보관).

```bash
openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -in keys/yujun-release.keystore.enc -out /tmp/yujun-release.keystore -pass file:<암호파일>
KS_ALIAS=yujun KS_PASSFILE=<암호파일> RELEASE=1 python3.14 tools/make_test_apk.py <zipalign> <apksigner> /tmp/yujun-release.keystore
```
복호화한 키와 암호 파일은 커밋하지 말 것.
