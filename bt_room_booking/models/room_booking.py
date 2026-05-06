from odoo import models, fields, api
from odoo.exceptions import ValidationError


class RoomBooking(models.Model):
    _name = 'room.booking'
    _description = 'Room Booking Model'
    _rec_name = 'room_id'

    employee_id = fields.Many2one('hr.employee', string='Employee', required=True)
    room_id = fields.Many2one('room.management', string='Room', required=True)
    start_date = fields.Datetime(string='From Date')
    end_date = fields.Datetime(string='To Date')
    status = fields.Selection([('draft', 'Draft'),
                               ('confirmed', 'Confirmed'),
                               ('done', 'Done')
                               ], default='draft', string='Status')

    @api.constrains('room_id', 'start_date', 'end_date')
    def date_checker(self):
        for record in self:
            if record.end_date < record.start_date:
                raise ValidationError('Invalid dates: End date cannot be earlier than start date.')

    def action_confirm(self):
        """Function when booking is confirmed"""
        for record in self:
            if record.status == 'draft':
                overlapping = self.env['room.booking'].search([
                    ('id', '!=', record.id),
                    ('status', '=', 'confirmed'),
                    ('room_id', '=', record.room_id.id),
                    ('start_date', '<', record.end_date),
                    ('end_date', '>', record.start_date)
                ])
                if overlapping:
                    """Shows notifications when there is already a booking for the date/time selected."""
                    return {
                        'type': 'ir.actions.client',
                        'tag': 'display_notification',
                        'params': {
                            'title': 'Room Unavailable',
                            'message': f'Room: {record.room_id.name} is already booked for this period. Please choose a different date/time.',
                            'type': 'warning',
                            'sticky': False,
                            'timeout': 4000,
                        }
                    }

                record.status = 'confirmed'
    def action_done(self):
        """Function when booking is done early"""
        self.ensure_one()
        self.status = 'done'
