# 🚪 몬티홀 게임쇼

Streamlit 기반 인터랙티브 몬티홀 게임. 문 하나를 선택하고 사회자가 염소 문을 연 뒤, 선택 유지 또는 변경으로 자동차를 찾아보세요. 누적 승률 그래프와 자동 시뮬레이션도 제공합니다.

## 실행

```bash
cd /home/kilroy/prj/montyhall
uv sync
uv run streamlit run app.py --server.address 0.0.0.0 --server.port 8500
```

브라우저에서 http://localhost:8500 을 여세요.

## 테스트

```bash
cd /home/kilroy/prj/montyhall
uv run pytest -q
```
