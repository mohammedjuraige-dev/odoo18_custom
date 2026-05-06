{
    'name': 'BT Room Booking',
    'version': '18.0.0.1',
    'summary': 'BT Room Booking',
    'description': """Module for Company Internal room booking""",
    'author': 'juraige',
    'depends':['base','hr'],
    'data': [
        'security/ir.model.access.csv',
        'views/menu_views.xml',
        'views/room_management_views.xml',
        'views/room_booking_views.xml',
    ],
    'license':'LGPL-3',
    'installable': True,
    'application': True,
}