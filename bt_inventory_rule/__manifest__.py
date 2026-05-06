{
    'name': 'inventory rule ',
    'version': '18.0.0.1',
    'summary': 'Inventory rule for Inventory Module ',
    'description': """Module for implementing inventory rule from bt_operation_rules.""",
    'author': 'juraige',
    'depends': ['bt_operation_rules','stock','product'],
    'data': [
        'security/ir.model.access.csv',
        'views/stock_picking_wizard_views.xml',
        'views/stock_quant_update_wizard_views.xml',
        'views/stock_quant_onhand_wizard_views.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
}