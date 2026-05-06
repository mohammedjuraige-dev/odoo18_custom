from odoo import models, fields, api


class EmployeeExtension(models.Model):
    _inherit = "hr.employee"
    assign_ids = fields.One2many('asset.management','employee_id',string='Assign_id')
    asset_count = fields.Integer(string='Asset Count',default=0,compute='_compute_asset_count')

    # @api.depends('assign_ids')
    def _compute_asset_count(self):
        for employee in self:
            employee.asset_count = self.env['asset.management'].search_count([
                ('employee_id.id','=',self.id),
                ('asset_status','=','assigned'),
            ])

    def action_view_asset(self):
        return {
            'name': 'employee',
            'type': 'ir.actions.act_window',
            'res_model': 'asset.management',
            'view_mode': 'list',
            'domain': [('asset_status','=','assigned'),
                       ('employee_id.id','=',self.id)
                       ],
            'target': 'current',
        }

