{
    'name': 'manufacturing rule ',
    'version': '18.0.0.1',
    'summary': 'Manufaturing rule for Manufacture Module ',
    'description': """Module for implementing manufacturing rule from bt_operation_rules.""",
    'author': 'juraige',
    'depends': ['bt_operation_rules', 'mrp', 'stock'],
    'data': [
        'security/ir.model.access.csv',
        'views/mrp_production_wizard_views.xml',

    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
}