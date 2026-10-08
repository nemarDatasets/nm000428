name = 'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX';
Fs= 30000; 
freq = 30000;
stft_total = {};
%load('XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX');

filetitle = '462ex';
eeg_data_total = {};


% chan = [3 4 5 19 22 24 26];
% lvf_start = [472 472 472 449 449.6 450.1 448.2];
% lvf_end = [488 488 488 470 462.3 468 475];
% chan_name = {'RPH3','RPH4','RPH5','LPH2','LPH5', 'LPH6', 'LPH8'};
chan = [33];
lvf_start = [511];
lvf_end = [515];
chan_name = {'462ex LEC'};

load(name);
use_chan = eeg.eeg_data(chan,:);
clear eeg
%spectrogram(use_chan, Fs/10, 0,  [8:50], Fs, 'yaxis');

for cc = 1:length(chan)
disp(chan(cc))
%use_chan = downsample(eeg.eeg_data(chan(cc),:),30);
%use_chan = downsample(use_chan.data, 32);
%load(strcat(name, num2str(cc), '.mat'));
%numTBins = length(use_chan(1,Fs*(lvf_start(cc)-180):Fs*(lvf_start(cc)+20)))/3255;
[s,f, t, ps] = spectrogram(use_chan(1,Fs*(lvf_start(cc)-43):(Fs*(lvf_start(cc)+17))), Fs/10, 0,  [8:80], Fs, 'yaxis');
stft_total{end+1} = {s,f,t,ps};
end

stft_plus = struct('stft', stft_total, 'lvf_start', lvf_start);

for cc = 1:length(stft_total)
    ps = cell2mat(stft_plus(cc).stft(1,4));
A = figure;
%figure
subplot(311);
image(ps(1:44, 1:end));
set(gca,'ydir','normal');
title(chan_name{cc})
%xticks([0,200,400,600,800,1000,1200,1400,1600,1800])
%xticks([.1:.1:.9])
%xticklabels(num2str([0:20:180]))
%set(gca, 'XTick', [-31:12:5])
set(gca, 'XTickLabel', [-43:10:17])
set(gca, 'YTickLabel', [])
%set(gca,'xtick',[])
ylabel('Frequency (Hz)')
xlabel('Time (s)')
%colorbar('TickLabels', [10:10:60]/100)
hold on

redline = zeros(1,45);
redline(:,:) = (lvf_end(cc)-lvf_start(cc)+43)*10;
plot(redline, [0:44], 'r')

subplot(312)
plot(1:length(Fs*(lvf_start(cc)-43):(Fs*(lvf_start(cc)+17))), use_chan(1,Fs*(lvf_start(cc)-43):(Fs*(lvf_start(cc)+17))))

hold on
redline = zeros(1,15001);
redline(:,:) = (lvf_end(cc)-lvf_start(cc)+43)*Fs;
plot(redline, [-5000:10000], 'r')
xlim([0,length(Fs*(lvf_start(cc)-43):(Fs*(lvf_start(cc)+17)))])
set(gca, 'XTickLabel', [-43:10:17])
set(gca, 'YTickLabel', [])
%set(gca,'xtick',[])
%set(gca, 'YTick', [4:10:44])
%set(gca, 'YTickLabel', [12:10:52])
%ylabel('μV')


%print(strcat(filetitle, num2str(cc)), '-dpng', '-r300') 
end

subplot(3, 1, 3)
hold on
k=0; 
set(gca,'xtick',[])
inh = [77 79 82 88 92];
exc = [68 70 71 72 73 74 75 76 78 80 81 83 84 85 86 87 89 90 91];
 for i =[exc inh] 
      v_Raster = DBfinal.Raster{i};
     k= k+1;
     if DBfinal.long_unit{i}==0
    for l= DBfinal.T_LVF{i}(1)* 10000 - 43* 10000  :length(DBfinal.Raster{i})
    Raster_LVF{i}(l) = v_Raster(l);
     if Raster_LVF{i}(l)==1
     x(1:2) = l-DBfinal.T_LVF{i}(1)* 10000 ;
     y(1:2)=[(k+3-.25) (k+3+.25)];
     if k <= 19
     plot(x/10000,y,'blue ', 'linewidth',.5);
     else
        plot(x/10000,y,'red', 'linewidth',.5); 
     end
     end
     end;
    end;
 end
 
 print('tf-compare_462', '-dpng', '-r300')