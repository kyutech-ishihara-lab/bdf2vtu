# Mesh File Converter (Patran -> ParaView)

Patran で作成した `bdf` ファイルを ParaView で読み込める `vtu` 形式に変換する Python スクリプト。

## Patran で `bdf` を出力

1. Meshing  : メッシュを分割
2. Properties: 材料特性を付与（ダミー可）
3. Analysis : `bdf` ファイルを出力
   - Action: [Analyze]
   - Object: [Entire Model]
   - Method: [Analysis Deck]
   - [Apply]

## ファイル形式を変換

`pat2vtu.py` で `bdf` を `vtu` に変換する。
実行には `meshio` モジュールが必要。

実行例：

```sh
# 環境のPythonを使って実行
python pat2vtu.py input.bdf output.vtu

# uv パッケージマネージャーを使用
uv run pat2vtu.py input.bdf output.vtu

# 2次要素を1次要素に落としてファイルサイズを削減する場合
uv run pat2vtu.py input.bdf output.vtu --linearize
```

> [!NOTE]
> `meshio convert` を直接使うと Patran 出力の CHEXA(6面体2次要素)の接続情報を
> 誤読して破損した `vtu` が生成されるため、必ず `pat2vtu.py` を使用すること。
> `pat2vtu.py` は6面体2次要素の修復を主目的としており、その他の整形式メッシュは
> meshio 互換の変換にフォールバックする。

## サンプルファイル

`bdf/` にサンプルの `bdf` ファイルを gzip 圧縮して置いている。
以下のように展開して使用する（元の `.gz` を残す場合は `-k` を付ける）。

```sh
gunzip -k bdf/trans37k.bdf.gz
```

## ParaView に入力

1. [Open] からスクリプトで生成した `vtu` ファイルを選択
2. Properties パネルから [Apply] を実行
3. Representation から適当なオプションを選択
   - Surface
   - Surface with Edges
   - Wireframe
   - etc..

![ウィンドウの様子](window.png)
*ウィンドウの様子*
