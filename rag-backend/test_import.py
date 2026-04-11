import traceback
try:
    import app.main
except Exception as e:
    with open('error.txt', 'w', encoding='utf-8') as out:
        out.write(traceback.format_exc())
