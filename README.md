# 한국 공중 전자전체계 10년 · GitHub Pages 배포

이 패키지는 발표용 웹페이지와 자료 아카이브를 함께 배포하는 정적 사이트입니다. 현재 발표용 웹페이지 ZIP의 24번째 버전을 기준으로 구성했습니다.

| 경로 | 용도 |
|---|---|
| `site/index.html` | 발표용 웹페이지 |
| `site/archive/index.html` | 자료 아카이브 |
| `site/img/`, `site/archive/img/` | 두 페이지의 이미지 |
| `scripts/check_site.py` | 내부 링크와 파일 검사 |
| `.github/workflows/pages.yml` | 변경 검사 및 Pages 배포 |

## 최초 설정

1. GitHub에서 배포할 저장소를 준비합니다. 이 패키지는 기본 브랜치가 `main`인 저장소를 기준으로 합니다. 공개 사이트의 방문자는 본문과 연결된 아카이브를 모두 열 수 있으므로, 공개 전에 두 페이지에 포함된 이름·사진·본문을 검토합니다.
2. 이 ZIP을 풉니다. GitHub Desktop으로 저장소를 복제한 뒤 ZIP의 **내용 전체**를 저장소 폴더 안에 복사합니다. `site`, `scripts`, `.github`가 저장소 바로 아래에 있어야 합니다. ZIP 파일 자체를 업로드할 필요는 없습니다. 변경 사항을 커밋하고 `main`에 푸시합니다. 기존 저장소에 같은 경로나 Pages 배포 워크플로가 있다면 파일을 덮기 전에 차이를 확인합니다.
3. 저장소의 **Settings → Pages → Build and deployment → Source**에서 **GitHub Actions**를 선택합니다. 첫 푸시가 이 설정보다 먼저 실행됐거나 최초 배포가 실패했다면 **Actions → Validate and deploy GitHub Pages → Run workflow**에서 `main`을 선택해 한 번 실행합니다.
4. **Actions**에서 검사와 배포가 성공했는지 확인합니다. 실제 사이트 주소는 **Settings → Pages** 또는 배포 실행 결과에서 복사합니다. 일반적인 프로젝트 주소는 `https://<계정명>.github.io/<저장소명>/`입니다. 본문에서 **자료 검색**을 선택해 아카이브로 이동한 뒤 **최종 제출 요약으로**를 눌러 돌아올 수 있습니다.

## 이후 업데이트

- GitHub의 `main`에 사이트 변경을 푸시하거나 PR을 병합하면 내부 링크와 파일을 검사한 뒤, 통과한 버전을 자동 배포합니다. PR에서는 검사만 실행합니다. 배포 후 본문과 아카이브가 HTTP로 열리는지도 확인합니다.
- ChatGPT에서 수정한 새 ZIP을 받으면 그 안의 웹 파일을 저장소의 `site/`에 반영하고 변경을 커밋합니다. 새 ZIP에서 삭제된 웹 파일이 있다면 저장소에서도 해당 파일을 반영합니다. ChatGPT 파일 변경과 GitHub 저장소는 자동으로 동기화되지 않습니다.
- 로컬에서는 저장소 최상단에서 `python3 scripts/check_site.py`로 검사할 수 있습니다. 웹페이지는 `python3 -m http.server 8000 --directory site`로 실행한 후 `http://localhost:8000/`에서 확인할 수 있습니다.

[GitHub Pages 게시 소스 설정](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)  
[GitHub Pages 워크플로](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
