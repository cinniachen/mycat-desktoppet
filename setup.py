"""
py2app setup for 傲娇黑靴果 GuoguoPet.
用法（在终端执行，不要用 WorkBuddy 运行）:
    cd /Users/cc/Documents/傲娇黑靴果/desktop-pet
    /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 setup.py py2app
    → 生成 dist/果果.app
"""
from setuptools import setup

APP = ['guoguo_pet.py']

OPTIONS = {
    'py2app': {
        'iconfile': 'guoguo.icns',
        'resources': ['assets'],   # 保持目录结构
        'plist': {
            'CFBundleName': '果果桌面宠物',
            'CFBundleDisplayName': '果果',
            'CFBundleIdentifier': 'com.guoguo.pet',
            'CFBundleVersion': '5.6',
            'CFBundleShortVersionString': '5.6',
            'LSUIElement': False,   # False = 有 Dock 图标，方便管理
            'NSHighResolutionCapable': True,
        },
    },
}

setup(
    app=APP,
    name='果果桌面宠物',
    version='5.6',
    options=OPTIONS,
    setup_requires=['py2app'],
)
