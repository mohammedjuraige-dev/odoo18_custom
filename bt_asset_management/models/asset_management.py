from odoo import models, fields


class AssetCreation(models.Model):
    _name = 'asset.management'
    _description = 'Asset Management Model'

    name = fields.Char(string='Asset name', required=True)
    category_id = fields.Many2one('category.master.data', string='Category', required=True)
    description = fields.Text(string='Asset description')
    active = fields.Boolean(string='Active', default=True)
    employee_id = fields.Many2one('hr.employee', string='Assigned To', required=True)
    asset_status = fields.Selection([('draft', 'Draft'),
                                     ('assigned', 'Assigned'),
                                     ('returned', 'Returned'), ], default='draft')
    serial_number = fields.Char(string='Serial Number')

    def confirm_asset(self):
        """Function works when confirm button is clicked"""
        self.asset_status = 'assigned'
        if self.category_id:
            shorten = self.category_id.name[:3]
            myid = self.id
            serial_number_chr = str(myid)
            self.serial_number = shorten + serial_number_chr
            print(self.serial_number)

    def return_asset(self):
        """Function works when return button is clicked"""
        self.asset_status = 'returned'
