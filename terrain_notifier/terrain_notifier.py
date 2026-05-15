# -*- coding: utf-8 -*-
from qgis.PyQt.QtCore import QSettings, QTranslator, QCoreApplication
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction
from .resources import *
from .terrain_notifier_dialog import TerrainNotifierDialog
import os.path

class TerrainNotifier:
    """QGIS Plugin Implementation."""

    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        locale = QSettings().value('locale/userLocale')[0:2]
        locale_path = os.path.join(
            self.plugin_dir,
            'i18n',
            'TerrainNotifier_{}.qm'.format(locale))

        if os.path.exists(locale_path):
            self.translator = QTranslator()
            self.translator.load(locale_path)
            QCoreApplication.installTranslator(self.translator)

        self.actions = []
        self.menu = self.tr(u'&Terrain Notifier')
        self.first_start = None

    def tr(self, message):
        return QCoreApplication.translate('TerrainNotifier', message)

    def add_action(self, icon_path, text, callback, enabled_flag=True, add_to_menu=True, add_to_toolbar=True, status_tip=None, whats_this=None, parent=None):
        icon = QIcon(icon_path)
        action = QAction(icon, text, parent)
        action.triggered.connect(callback)
        action.setEnabled(enabled_flag)
        if status_tip is not None:
            action.setStatusTip(status_tip)
        if whats_this is not None:
            action.setWhatsThis(whats_this)
        if add_to_toolbar:
            self.iface.addToolBarIcon(action)
        if add_to_menu:
            self.iface.addPluginToMenu(self.menu, action)
        self.actions.append(action)
        return action

    def initGui(self):
        icon_path = ':/plugins/terrain_notifier/icon.png'
        self.add_action(
            icon_path,
            text=self.tr(u'Terrain Notifier'),
            callback=self.run,
            parent=self.iface.mainWindow())
        self.first_start = True

    def unload(self):
        for action in self.actions:
            self.iface.removePluginMenu(self.tr(u'&Terrain Notifier'), action)
            self.iface.removeToolBarIcon(action)

    def run(self):
        from qgis.utils import iface
        from qgis.core import Qgis
        import winsound
        import processing 

        # 1. 処理対象のレイヤを取得
        layer = iface.activeLayer()
        if not layer:
            iface.messageBar().pushMessage("エラー", "解析するDEMレイヤを選択してください", level=Qgis.MessageLevel.Critical)
            return

        # 2. 処理開始の通知
        iface.messageBar().pushMessage("開始", "傾斜量（Slope）の解析を開始します...", level=Qgis.MessageLevel.Info, duration=3)

        try:
            # 3. 解析の設定と実行
            params = {
                'INPUT': layer,
                'BAND': 1,
                'SCALE': 1,
                'AS_PERCENT': False,
                'EDGES': False,
                'ZEVENBERGEN': False,
                'OPTIONS': '',
                'OUTPUT': 'TEMPORARY_OUTPUT' 
            }
            result = processing.run("gdal:slope", params)
            
            # 4. 解析結果のパスをラスタレイヤとしてマップに読み込む
            iface.addRasterLayer(result['OUTPUT'], "傾斜量(Slope)")

            # 5. 完了のポップアップ通知と音！
            iface.messageBar().pushMessage("完了", "傾斜量の解析が正常に終了しました！", level=Qgis.MessageLevel.Success, duration=5)
            winsound.Beep(2000, 150)
            winsound.Beep(2000, 150)

        except Exception as e:
            # エラー発生時の通知
            iface.messageBar().pushMessage("エラー", f"失敗しました: {e}", level=Qgis.MessageLevel.Critical)