{
    'name': 'purchase rule ',
    'version': '18.0.0.1',
    'summary': 'Purchase rule for Purchase Module ',
    'description': """Module for implementing purchase rule from bt_operation_rules.""",
    'author': 'juraige',
    'depends': ['bt_operation_rules'],
    'data': [
        'security/ir.model.access.csv',
        'views/purchase_order_wizard_views.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
}