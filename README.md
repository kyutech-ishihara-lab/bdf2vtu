# Mesh File Converter (Patran -> ParaView)

Patran で作成した `bdf` ファイルを ParaView で読み込める `vtu` 形式に変換する Python スクリプト。

## Patran で `bdf` を出力

1. Meshing  : メッシュを分割
2. Propaties: 材料特性を付与（ダミー可）
3. Analysis : `bdf` ファイルを出力
   - Action: [Analyze]
   - Object: [Entire Model]
   - Method: [Analysis Deck]
   - [Apply]

## ファイル形式を変換

`pat2vtu.py` で `bdf` を `vtu` に変換する。
実行には `meshio` モジュールが必要。

実行例：

```python
# 環境のPythonを使って実行
meshio convert input.bdf output.vtu

# uv パッケージマネージャーを使用
uv run meshio convert input.bdf output.vtu
```

> [!NOTE]
> `pat2vtu.py` は6面体2次要素を前提としているため、他のメッシュ形式では適切な `vtu` ファイルが生成できません。

## ParaView に入力

1. [Open] から Patran で出力した `bdf` ファイルを選択
2. Propaties パネルから [Apply] を実行
3. Representation から適当なオプションを選択
   - Surface
   - Surface with Edges
   - Wireframe
   - etc..

![ウィンドウの様子](window.png)
*ウィンドウの様子*
