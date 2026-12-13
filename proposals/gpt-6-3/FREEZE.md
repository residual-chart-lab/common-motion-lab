# GPT-6.3案　検査版の固定

2026年12月13日。原稿と検算のローカルコミットは `45a0bf15c0db6198528e33f7164d7ff219a069bc`。この記録はその後に追加した。

- 共通資料は [e108f91](https://github.com/residual-chart-lab/common-motion-lab/tree/e108f9175e8ac9f4f2e5a1de3dbe463aacb87e40/brief)。Astra・Solの第一稿はこの版では雛形。共通の出発記録とアキとの対話に基づく第三の候補。
- [3+1](https://github.com/residual-chart-lab/three-plus-one/tree/8e1031827f0f1106ea3a75b02b2be0e9721bba3a/src/threeplusone) は横断面・双対正四面体・相対角・枝選択を参照。02と03の three に原実装とライセンスを収録。
- [自由数](https://github.com/residual-chart-lab/free-number-core/tree/bbb47f7b819d7dcabaa899ab022ac64e251954f8/runtime/free_numbers) は生成式、保存と復元、隙間応答を使用。01と02に実行層、ライセンス、各ファイルのGit blob IDを同梱。原票の改行はGitでLFに統一。
- [TEのRR62](https://github.com/residual-chart-lab/time-engine/blob/ae9c53e03929deca3889627c9920165dd921dd59/docs/RR62_DEMAND_DIRECTED_RESIDUE.md) で先に扱った結果拘束と順序差、アキから聞いたY軸理論と蜜の説明が先行する。今回はTEの認証器から独立した有限検査。
- 追加仮定は、離散的な三目印、短い向きでの接続、読んだ枠を P に用いる規則。採用する M の時点は外から指定する。共通ブリーフの「読むこと自体の発生」と結果拘束を内側で扱う仕組みは引き続き研究対象。

この版で再実行したのは checks/common.py、01/check.py、02/gaps.py、02/lift.py、03/audit.py。02の分岐走査と03の全軌道の再積分には、当時の原票および再実行用コードを収めた。日本語の標準出力を扱う場合は Python 3.12 の -X utf8 を利用できる。
