
 %%Gaussian Kernel Function for spike rate

 function [db]= Gaussian_Kernel_Rev(unit_num, db)
 
y=db.Raster{unit_num};%(1:DBfinal.T_LVF{1}(2)*10000);
plot(y)
hold on

k = gausswin(100000);
z=conv(double(y),k);
z=z(ceil(length(k)/2):end-floor(length(k)/2));

% plot(z, '-r');
 db.gaussian_100{unit_num} = z;
 end
