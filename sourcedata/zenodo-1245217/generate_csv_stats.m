function [data, loc, ei, pat] = generate_csv_stats(db) 
% To smoothen the firing rate of spikes, we feed a gaussian function with 100 ms kernel (in data base we have (kernels= 200, 50 ms as well)
% to raster plot and we want to see the how the inhibitory and excitatory neurons are changing in
% term of firing before and after LVF in 3 different rigions separately and just in SOZ

length_raster = cellfun('length',db.Raster);
%length_raster = length(db.Raster{1});
max_length_raster = max(length_raster);
for i = 1:length(db.Raster)
db.Raster{i}(length(db.Raster{i})+1:max_length_raster)=0;
end

length_gaussian = cellfun('length',db.gaussian_100);
max_length_gaussian = max(length_gaussian);
for i = 1:length(db.gaussian_100)
db.gaussian_100{i}(length(db.gaussian_100{i})+1:max_length_gaussian)=0;
end

%% ALigne all Guassian functions to the start of LVF
for i = 1:207
    shift = db.T_LVF{i}(1)*10000;
    T_B = 0:max_length_raster-1;
    T_B = T_B - shift;
    ind = find(T_B > -150*10000  & T_B < max_length_raster-shift); 
    gaussian_100_new{i} = db.gaussian_100{i}(ind);
end

%% From end of LVF to the end of the maximum LVF should be NAN
     for i = 1:207 
        ind_end = find (T_B== (db.T_LVF{i}(2)* 10000 )+ 150*10000);
        gaussian_100_new{i}(ind_end :end) =NaN;
        if db.T_LVF{i}(1)* 10000 <150* 10000
            new_vec_100=[nan(1,(150* 10000 - db.T_LVF{i}(1)* 10000))  gaussian_100_new{i}];%we need to add NaN at the begining of those who has less than 100 sec
           gaussian_100_new{i} = new_vec_100;
            %figure; plot(T_B_new, gaussian_new{i});
        end
     end
     
 length_gaussian_100_new = cellfun('length',gaussian_100_new);
max_length_gaussian_100_new = max(length_gaussian_100_new);
for i = 1:length(length_gaussian_100_new)
gaussian_100_new{i}(length(gaussian_100_new{i})+1:max_length_gaussian_100_new)=NaN;
end    

data=[];
patient=[];
ei=[];
loc=[];

% Hippocampus SOZ 1 
% Entorhinal Cortex SOZ 2
% Amygdala SOZ 3
pat_index=[];

%% calculate the mean and STD for hippocampus 
Hippo_index = [28:30, 44, 45, 46, 48:56, 62:66  72: 76, 84:91, 112, 113,...
    122:125,140:147,182:186];
inhib_hippo = [44, 62, 63, 88, 113, 123];

excit_hippo = setdiff(Hippo_index,inhib_hippo);
for i = 1: length(excit_hippo)
   gaus_hippo_units(i,:) = gaussian_100_new{excit_hippo(i)};
   temp_pat=db.patient(excit_hippo(i));
   temp_pat=cell2mat(temp_pat);
   pat_index=[pat_index temp_pat];
end


for i = 1: length(inhib_hippo)
   gaus_inhib_hippo_units(i,:) = gaussian_100_new{inhib_hippo(i)};
   temp_pat=db.patient(inhib_hippo(i));
   temp_pat=cell2mat(temp_pat);
   pat_index=[pat_index temp_pat];
end

hip_e=gaus_hippo_units(:,1:(10000*200));
hip_i=gaus_inhib_hippo_units(:,1:(10000*200));

clear gaus_hippo_units gaus_inhib_hippo_units

ds_hip_e=[];
for i=1:46
temp=hip_e(i,:);
ds_hip_e(i,:)=downsample(temp,(10000/100));
end;
ds_hip_i=[];
for i=1:6
temp=hip_i(i,:);
ds_hip_i(i,:)=downsample(temp,(10000/100));
end;

clear hip_e hip_i

data_temp=vertcat(ds_hip_e,ds_hip_i);
data=vertcat(data, data_temp);
ei_temp=ones(52,1);
ei_temp(1:46)=0;
ei_temp(47:52)=1;
ei=vertcat(ei, ei_temp);
loc_temp=ones(52,1);
loc=vertcat(loc, loc_temp);

   %% Entorhinal Cortex
   ent = [ 20:27, 83, 106: 111, 127:131, 162:167, 175:181, 199:202];
   inhib_ent = [20, 23, 24, 25, 108, 127, 128];
   ex_ent=setdiff(ent,inhib_ent);
   
for i = 1: length(inhib_ent)
   gaus_inhib_ent_units(i,:) = gaussian_100_new{inhib_ent(i)};
   temp_pat=db.patient(inhib_ent(i));
   temp_pat=cell2mat(temp_pat);
   pat_index=[pat_index temp_pat];
end
   
for i = 1: length(ex_ent)
   gaus_exc_ent_units(i,:) = gaussian_100_new{ex_ent(i)};
   temp_pat=db.patient(ex_ent(i));
   temp_pat=cell2mat(temp_pat);
   pat_index=[pat_index temp_pat];
end

ec_e=gaus_exc_ent_units(:,1:(10000*200));
ec_i=gaus_inhib_ent_units(:,1:(10000*200));

clear gaus_exc_ent_units gaus_inhib_ent_units

ds_ec_e=[];
for i=1:30
temp=ec_e(i,:);
ds_ec_e(i,:)=downsample(temp,(10000/100));
end;
ds_ec_i=[];
for i=1:7
temp=ec_i(i,:);
ds_ec_i(i,:)=downsample(temp,(10000/100));
end;

clear ec_e ec_i

data_temp=vertcat(ds_ec_e,ds_ec_i);
data=vertcat(data, data_temp);
ei_temp=ones(37,1);
ei_temp(1:30)=0;
ei_temp(31:37)=1;
ei=vertcat(ei, ei_temp);
loc_temp=ones(37,1);
loc_temp(:)=2;
loc=vertcat(loc, loc_temp);

%% Amygdala
   am_units = [ 1:4, 17:19, 31, 33, 35: 39, 92, 100: 106, 114:120, 132:133,135:139, 159:161, 168:174, 194:198];
   inhib_am = [18	31	33	37	38	39	92	100	102	103	104	105	115	132	133	135	137	138	159	160	161	168	170	172	173	195	197];
   ex_am=setdiff(am_units,inhib_am);
   
for i = 1: length(inhib_am)
   gaus_inhib_am_units(i,:) = gaussian_100_new{inhib_am(i)};
   temp_pat=db.patient(inhib_am(i));
   temp_pat=cell2mat(temp_pat);
   pat_index=[pat_index temp_pat];
end

for i = 1: length(ex_am)
   gaus_ex_am_units(i,:) = gaussian_100_new{ex_am(i)};
   temp_pat=db.patient(ex_am(i));
   temp_pat=cell2mat(temp_pat);
   pat_index=[pat_index temp_pat];
end

a_e=gaus_ex_am_units(:,1:(10000*200));
a_i=gaus_inhib_am_units(:,1:(10000*200));

clear gaus_inhib_am_units gaus_ex_am_units

ds_a_e=[];
for i=1:24
temp=a_e(i,:);
ds_a_e(i,:)=downsample(temp,(10000/100));
end;
ds_a_i=[];
for i=1:27
temp=a_i(i,:);
ds_a_i(i,:)=downsample(temp,(10000/100));
end;

clear a_e a_i

data_temp=vertcat(ds_a_e,ds_a_i);
data=vertcat(data, data_temp);
ei_temp=ones(51,1);
ei_temp(1:24)=0;
ei_temp(25:51)=1;
ei=vertcat(ei, ei_temp);
loc_temp=ones(51,1);
loc_temp(:)=3;
loc=vertcat(loc, loc_temp);
pat=pat_index;



