# Workmate・AgentCore構成図のレイアウト参考

2つの構成例を、WorkmateまたはAgentCore構成図の情報配置とdraw.io編集方法を検討するための正本サンプルとして保存する。作図前に画像を目視し、対応する`.drawio`の座標、サイズ、レーン、線経路、スタイルを確認する。

## 適用範囲

- AWS Cloud、AWS account、Region、CloudFormation Stack、ローカル環境などの境界の見せ方
- 実行、認証、デプロイ、データ、監視を別レーンへ分ける考え方
- サービスアイコン、公式サービス名、薄灰色の補足カードを縦に揃える配置
- 主経路を左から右へ読み、補助経路を上下へ逃がす構成
- `.drawio`内のグループ枠、埋め込みAWSアイコン、直交edge、ラベル位置の実装例

これらはレイアウトとdraw.io実装の正本であり、作図対象の構成事実、リソース所属、通信方向、IAM権限の正本ではない。対象プロジェクトの理解ガイド、IaC、実装とAWS公式Architecture Iconsを優先する。画像内に対象構成と異なるBFF、PostgreSQL、X-Rayなどがあっても転用しない。

## サンプル

### Workmate Serverless：AWS構成図

![CloudFormation Stack、Region、公開入口、実行、認証、データ、ログを一枚へ整理した例](visual-samples/serverless-architecture.png)

編集可能な正本: [serverless-architecture.drawio](drawio-samples/serverless-architecture.drawio)

参考にする点:

- 利用者環境とAWS accountを左右に分ける
- AWS account、CloudFormation Stack、Regionを色の異なる境界で示す
- 主経路を中央へ水平に通し、認証、データ、ログを下へ配置する
- 配置・管理経路は上側へ逃がし、実行経路と混線させない

注意: StackとRegionは別軸の集合である。画像の入れ子をそのままコピーせず、対象IaCの実際の包含関係を復元する。

### Workmate — 実行・データ経路

![ローカル環境、AgentCore Runtime、Bedrock、監視、クロスリージョン推論を分けた例](visual-samples/runtime-and-deployment-architecture.png)

編集可能な正本: [runtime-and-deployment-architecture.drawio](drawio-samples/runtime-and-deployment-architecture.drawio)

参考にする点:

- ローカル環境とAWS Cloudを大きく左右へ分離する
- Browser、Frontend/BFF、AgentCore Runtime、Bedrockを水平な主経路へ置く
- ローカルDBとAWSのログ・トレースを主経路の下へ配置する
- AWS-managedなクロスリージョン対象をデプロイ先Region枠の外へ分離する

注意: クロスリージョン推論の対象リージョンはモデルと推論プロファイルで異なるため、作図対象のモデルカタログとIAMリソースARNから確定する。

## 使い方

1. 2枚の画像を見て、対象構成に近い主レーンと境界構成を選ぶ。
2. 対応する`.drawio`を開き、流用する要素の`mxCell`スタイルと寸法を確認する。
3. 対象の理解ガイドから必要なノードとedgeだけを再構築する。参照図のサービスをそのままコピーしない。
4. 初回レンダリング後は参照画像と並べ、情報密度、余白、中央の主経路、上下レーンの分離を比較する。

## サンプルの読み方

Workmate は同梱構成例の名前であり、利用環境に必要な製品ではない。図中のロール・Stack・DB・Cookie名、相対パス、localhost、リージョンは構成例の論理名・設定例として読む。実際の資格情報は含まない。利用先の実装から対応する名前と設定を決める。

実行・データ経路のPNGは対応するdraw.ioの1ページ目。2ページ目にはデプロイとIAMの編集例を収録している。PNGはレイアウト参考であり、全ページの検証済み出力ではない。

同じレイアウトを参照するJPEGも同梱する: [サーバーレスBFF](visual-samples/workmate-serverless-bff.jpg)、[実行・データ経路](visual-samples/workmate-runtime-data-path.jpg)。
