try:
    import controller_canonical as cc
    ctl = cc.create_mirsyma_controller()
    print("OK: canonical import and factory available")
except Exception as e:
    print("ERROR:", e)
