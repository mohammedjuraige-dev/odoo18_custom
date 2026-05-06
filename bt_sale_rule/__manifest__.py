{
    'name': 'sale rule ',
    'version': '18.0.0.1',
    'summary': 'Sale rule for Sales Module ',
    'description': """Module for implementing sale rule from bt_operation_rules.""",
    'author': 'juraige',
    'depends': ['bt_operation_rules'],
    'data': [
        'security/ir.model.access.csv',
        'views/sale_order_wizard_views.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
}