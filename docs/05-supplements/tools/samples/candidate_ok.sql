INSERT OVERWRITE TABLE dm_gold_channel_page_1d PARTITION (dt='${dt}')
SELECT
  a.dt,
  a.channel_code,
  COUNT(DISTINCT a.user_pin) AS expo_user_cnt,
  SUM(COALESCE(b.pay_amt, 0)) AS pay_amt,
  MAX(a.bank_code) AS bank_code
FROM dwd_gold_channel_expo_1d a
LEFT JOIN dwd_gold_pay_1d b
  ON a.user_pin = b.user_pin AND a.dt = b.dt
WHERE a.is_test_account = 0 AND b.is_test_account = 0
GROUP BY a.dt, a.channel_code
