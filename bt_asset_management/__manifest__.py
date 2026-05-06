{
    'name': 'BT Asset Management',
    'version': '18.0.0.1',
    'category': 'Tools',
    'summary': 'BT Asset Management',
    'description': """Module to manage assets""",
    'author': 'juraige',
    'depends': ['base','hr'],
    'data': [
        'security/ir.model.access.csv',
        'security/groups.xml',
        'views/asset_management_views.xml',
        'views/menu_views.xml',
        'views/category_master_data_views.xml',
        'views/employee_extension_views.xml',



    ],
    'license':'LGPL-3',
    'installable': True,
    'application': True,
}