{
    'name': 'BT Operation Rules',
    'version': '18.0.0.1',
    'summary': 'BT Operation Rules',
    'description': """Rules for managing sales,purchase etcc""",
    'author': 'juraige',
    'depends': ['base','mail','sale'],
    'data': [
        'security/ir.model.access.csv',
        'security/groups.xml',
        'views/menu_views.xml',
        'views/operation_rules_views.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
}