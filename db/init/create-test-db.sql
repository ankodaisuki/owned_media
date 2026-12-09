-- 手元の PostgreSQL（compose.yaml の db）を、初めて起動したときだけ流れる SQL
-- テスト用の DB を、開発用の DB（owned_media）とは別に作る。テストが、開発用の記事を消さないようにするため
CREATE DATABASE owned_media_test;
