from odoo import models, fields


class RoomManagement(models.Model):
    _name = 'room.management'
    _description = 'Room Management Model'

    name = fields.Char(string='Room name',required=True)
    room_code = fields.Char(string='Room Code',required=True)
    active = fields.Boolean(default=True,string='Active')
    booking_ids = fields.One2many(comodel_name='room.booking',inverse_name='room_id',string='Bookings')
    _sql_constraints = [
        ('room_code_unique', 'unique(room_code)', 'Room Code must be unique!')
    ]

