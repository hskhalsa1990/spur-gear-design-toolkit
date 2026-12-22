# ਗੇਅਰ ਟੂਲਕਿੱਟ: ਵਰਤੋਂ ਗਾਈਡ

## ਸ਼ੁਰੂ ਕਿਵੇਂ ਕਰੀਏ
1. `pip install -r requirements.txt`
2. `streamlit run app.py`
3. ਖੱਬੇ sidebar ਵਿੱਚ material, power (kW), pinion rpm, ਦੰਦ, module ਅਤੇ face width ਭਰੋ।
4. **Design → Dashboard** ਖੋਲ੍ਹੋ।

## ਨਤੀਜੇ ਕਿਵੇਂ ਸਮਝੀਏ
- **Bending SF:** ਦੰਦ ਟੁੱਟਣ ਤੋਂ ਸੁਰੱਖਿਆ। Dashboard ਦਾ ਟੀਚਾ 1.5 ਤੋਂ ਸ਼ੁਰੂ ਹੁੰਦਾ ਹੈ।
- **Pitting SF:** ਦੰਦ ਦੀ ਸਤ੍ਹਾ ਖਰਾਬ ਹੋਣ ਤੋਂ ਸੁਰੱਖਿਆ। ਟੀਚਾ 1.2 ਤੋਂ ਸ਼ੁਰੂ ਹੁੰਦਾ ਹੈ।
- **FAIL** ਆਵੇ ਤਾਂ "Passing module / face options" ਸਾਰਣੀ ਵੇਖੋ।

## ਆਮ ਕੰਮ
- ਤੈਅ shaft ਦੂਰੀ ਲਈ ਗੇਅਰ: Dashboard → Fit an existing centre distance
- 3D ਮਾਡਲ: Design → 3D studio (internet ਚਾਹੀਦਾ ਹੈ)
- ਰਿਪੋਰਟਾਂ: Dashboard → Project pack
- ਅਣਜਾਣ ਗੇਅਰ ਦੀ ਪਛਾਣ: Analysis → ML / Vision

## ਜ਼ਰੂਰੀ ਸੂਚਨਾ
ਇਹ ਮੁੱਢਲੇ ਅੰਦਾਜ਼ੇ ਲਈ ਟੂਲ ਹੈ। ਅਸਲੀ ਮਸ਼ੀਨ ਲਈ ਡਿਜ਼ਾਈਨ ਨੂੰ standard (ISO / AGMA) ਅਨੁਸਾਰ ਕਿਸੇ ਯੋਗ ਇੰਜੀਨੀਅਰ ਤੋਂ ਜਾਂਚ ਕਰਵਾਓ।
