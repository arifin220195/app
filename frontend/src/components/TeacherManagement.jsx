import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Badge } from '@/components/ui/badge';
import { toast } from 'sonner';
import { Plus, Search, Edit, Trash2, Mail, Phone, MapPin, UserCheck, Calendar, BookOpen, Award } from 'lucide-react';

const TeacherManagement = () => {
  const [teachers, setTeachers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [editingTeacher, setEditingTeacher] = useState(null);
  const [formData, setFormData] = useState({
    teacher_id: '',
    name: '',
    email: '',
    phone: '',
    address: '',
    subject_specialization: '',
    qualifications: '',
    hire_date: ''
  });

  useEffect(() => {
    fetchTeachers();
  }, []);

  const fetchTeachers = async () => {
    try {
      const response = await axios.get('/teachers');
      setTeachers(response.data);
    } catch (error) {
      toast.error('Gagal memuat data guru');
      console.error('Error fetching teachers:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingTeacher) {
        await axios.put(`/teachers/${editingTeacher.id}`, formData);
        toast.success('Data guru berhasil diupdate');
      } else {
        await axios.post('/teachers', formData);
        toast.success('Guru berhasil ditambahkan');
      }
      
      fetchTeachers();
      resetForm();
      setIsDialogOpen(false);
    } catch (error) {
      toast.error('Gagal menyimpan data guru');
      console.error('Error saving teacher:', error);
    }
  };

  const handleEdit = (teacher) => {
    setEditingTeacher(teacher);
    setFormData({
      teacher_id: teacher.teacher_id,
      name: teacher.name,
      email: teacher.email,
      phone: teacher.phone,
      address: teacher.address,
      subject_specialization: teacher.subject_specialization,
      qualifications: teacher.qualifications,
      hire_date: teacher.hire_date
    });
    setIsDialogOpen(true);
  };

  const handleDelete = async (teacherId) => {
    if (!window.confirm('Apakah Anda yakin ingin menghapus guru ini?')) return;
    
    try {
      await axios.delete(`/teachers/${teacherId}`);
      toast.success('Guru berhasil dihapus');
      fetchTeachers();
    } catch (error) {
      toast.error('Gagal menghapus guru');
      console.error('Error deleting teacher:', error);
    }
  };

  const resetForm = () => {
    setFormData({
      teacher_id: '',
      name: '',
      email: '',
      phone: '',
      address: '',
      subject_specialization: '',
      qualifications: '',
      hire_date: ''
    });
    setEditingTeacher(null);
  };

  const filteredTeachers = teachers.filter(teacher =>
    teacher.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    teacher.teacher_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
    teacher.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
    teacher.subject_specialization.toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="flex justify-between items-center">
          <h1 className="text-2xl font-bold">Loading...</h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3, 4, 5, 6].map(i => (
            <Card key={i} className="animate-pulse">
              <CardContent className="p-6">
                <div className="h-40 bg-slate-200 rounded"></div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6" data-testid="teacher-management">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold text-slate-800">Manajemen Guru</h1>
          <p className="text-slate-600 mt-1">Kelola data guru dan tenaga pengajar</p>
        </div>
        
        <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
          <DialogTrigger asChild>
            <Button 
              onClick={resetForm}
              className="bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 text-white shadow-lg"
              data-testid="add-teacher-button"
            >
              <Plus className="w-4 h-4 mr-2" />
              Tambah Guru
            </Button>
          </DialogTrigger>
          
          <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
            <DialogHeader>
              <DialogTitle>
                {editingTeacher ? 'Edit Guru' : 'Tambah Guru Baru'}
              </DialogTitle>
            </DialogHeader>
            
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="teacher_id">ID Guru</Label>
                  <Input
                    id="teacher_id"
                    value={formData.teacher_id}
                    onChange={(e) => setFormData(prev => ({ ...prev, teacher_id: e.target.value }))}
                    placeholder="TCH001"
                    required
                    data-testid="teacher-id-input"
                  />
                </div>
                
                <div>
                  <Label htmlFor="name">Nama Lengkap</Label>
                  <Input
                    id="name"
                    value={formData.name}
                    onChange={(e) => setFormData(prev => ({ ...prev, name: e.target.value }))}
                    placeholder="Nama lengkap guru"
                    required
                    data-testid="teacher-name-input"
                  />
                </div>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="email">Email</Label>
                  <Input
                    id="email"
                    type="email"
                    value={formData.email}
                    onChange={(e) => setFormData(prev => ({ ...prev, email: e.target.value }))}
                    placeholder="email@example.com"
                    required
                    data-testid="teacher-email-input"
                  />
                </div>
                
                <div>
                  <Label htmlFor="phone">Nomor Telepon</Label>
                  <Input
                    id="phone"
                    value={formData.phone}
                    onChange={(e) => setFormData(prev => ({ ...prev, phone: e.target.value }))}
                    placeholder="+62-xxx-xxxx-xxxx"
                    required
                    data-testid="teacher-phone-input"
                  />
                </div>
              </div>
              
              <div>
                <Label htmlFor="address">Alamat</Label>
                <Textarea
                  id="address"
                  value={formData.address}
                  onChange={(e) => setFormData(prev => ({ ...prev, address: e.target.value }))}
                  placeholder="Alamat lengkap guru"
                  required
                  data-testid="teacher-address-input"
                />
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="subject_specialization">Spesialisasi Mata Pelajaran</Label>
                  <Input
                    id="subject_specialization"
                    value={formData.subject_specialization}
                    onChange={(e) => setFormData(prev => ({ ...prev, subject_specialization: e.target.value }))}
                    placeholder="Matematika, Bahasa Inggris, dll"
                    required
                    data-testid="teacher-subject-input"
                  />
                </div>
                
                <div>
                  <Label htmlFor="hire_date">Tanggal Bergabung</Label>
                  <Input
                    id="hire_date"
                    type="date"
                    value={formData.hire_date}
                    onChange={(e) => setFormData(prev => ({ ...prev, hire_date: e.target.value }))}
                    required
                    data-testid="teacher-hire-date-input"
                  />
                </div>
              </div>
              
              <div>
                <Label htmlFor="qualifications">Kualifikasi & Sertifikat</Label>
                <Textarea
                  id="qualifications"
                  value={formData.qualifications}
                  onChange={(e) => setFormData(prev => ({ ...prev, qualifications: e.target.value }))}
                  placeholder="S.Pd, M.Ed, Sertifikat Guru, dll"
                  required
                  data-testid="teacher-qualifications-input"
                />
              </div>
              
              <div className="flex justify-end space-x-2 pt-4">
                <Button 
                  type="button" 
                  variant="outline" 
                  onClick={() => setIsDialogOpen(false)}
                  data-testid="cancel-teacher-button"
                >
                  Batal
                </Button>
                <Button 
                  type="submit"
                  className="bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700"
                  data-testid="save-teacher-button"
                >
                  {editingTeacher ? 'Update' : 'Simpan'}
                </Button>
              </div>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      {/* Search */}
      <div className="flex items-center space-x-2 max-w-md">
        <Search className="w-4 h-4 text-slate-400" />
        <Input
          placeholder="Cari guru berdasarkan nama, ID, email, atau mata pelajaran..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="flex-1"
          data-testid="search-teacher-input"
        />
      </div>

      {/* Teachers Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredTeachers.map((teacher) => (
          <Card key={teacher.id} className="hover:shadow-lg transition-shadow duration-300 group">
            <CardContent className="p-6">
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <div className="flex items-center space-x-2 mb-2">
                    <Badge variant="secondary" className="text-xs">
                      {teacher.teacher_id}
                    </Badge>
                    <Badge variant="outline" className="text-xs bg-emerald-50 text-emerald-700">
                      <BookOpen className="w-3 h-3 mr-1" />
                      {teacher.subject_specialization}
                    </Badge>
                  </div>
                  <h3 className="font-semibold text-lg text-slate-800 group-hover:text-emerald-600 transition-colors">
                    {teacher.name}
                  </h3>
                </div>
                
                <div className="flex space-x-1 opacity-0 group-hover:opacity-100 transition-opacity">
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => handleEdit(teacher)}
                    className="text-emerald-600 hover:text-emerald-700 hover:bg-emerald-50"
                    data-testid={`edit-teacher-${teacher.teacher_id}`}
                  >
                    <Edit className="w-4 h-4" />
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => handleDelete(teacher.id)}
                    className="text-red-600 hover:text-red-700 hover:bg-red-50"
                    data-testid={`delete-teacher-${teacher.teacher_id}`}
                  >
                    <Trash2 className="w-4 h-4" />
                  </Button>
                </div>
              </div>
              
              <div className="space-y-3">
                <div className="flex items-center text-sm text-slate-600">
                  <Mail className="w-4 h-4 mr-2" />
                  <span className="truncate">{teacher.email}</span>
                </div>
                
                <div className="flex items-center text-sm text-slate-600">
                  <Phone className="w-4 h-4 mr-2" />
                  <span>{teacher.phone}</span>
                </div>
                
                <div className="flex items-center text-sm text-slate-600">
                  <MapPin className="w-4 h-4 mr-2" />
                  <span className="truncate">{teacher.address}</span>
                </div>
                
                <div className="flex items-center text-sm text-slate-600">
                  <Calendar className="w-4 h-4 mr-2" />
                  <span>Bergabung: {new Date(teacher.hire_date).toLocaleDateString('id-ID')}</span>
                </div>
                
                <div className="border-t pt-3 mt-3">
                  <div className="flex items-center text-sm text-slate-600 mb-2">
                    <Award className="w-4 h-4 mr-2 text-emerald-600" />
                    <span className="font-medium">Kualifikasi:</span>
                  </div>
                  <p className="text-sm text-slate-600 ml-6 leading-relaxed">
                    {teacher.qualifications}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {filteredTeachers.length === 0 && (
        <div className="text-center py-12">
          <UserCheck className="w-12 h-12 text-slate-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-slate-600 mb-2">
            {searchTerm ? 'Tidak ada guru yang cocok' : 'Belum ada data guru'}
          </h3>
          <p className="text-slate-500">
            {searchTerm ? 'Coba kata kunci lain' : 'Tambahkan guru pertama Anda'}
          </p>
        </div>
      )}
    </div>
  );
};

export default TeacherManagement;