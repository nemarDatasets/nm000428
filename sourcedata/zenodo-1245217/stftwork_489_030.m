files=dir('XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX');
Fs= 40000; 
freq = 40000;
stft_total = {};

filetitle = '489_030';
eeg_data_total = {};

chan = [1 2 3 4 5 6 7];
lvf_start = [889 889 889 889 889 889 889];
lvf_end = [900.5 900.5 901 901 902 901 902];
chan_name = {'498_030 LEC'};

for cc = 1:length(chan)
disp(chan(cc))
fname=[files(cc+2).folder '/' files(cc+2).name];
load(fname)
use_chan=data;
[s,f, t, ps] = spectrogram(use_chan(1,Fs*(lvf_start(cc)-186):(Fs*(lvf_start(cc)+11))), Fs/10, 0,  [8:80], Fs, 'yaxis');
stft_total{end+1} = {s,f,t,ps};

end

stft_plus = struct('stft', stft_total, 'lvf_start', lvf_start);

save('stftwork_498030.mat','stft_plus');
for cc = 1:length(stft_total)
    ps = cell2mat(stft_plus(cc).stft(1,4));
A = figure;
subplot(311);
image(ps(1:44, 1:end));
set(gca,'ydir','normal');
set(gca, 'XTickLabel', [])
set(gca, 'YTickLabel', [])
set(gca,'xtick',[])
ylabel('Frequency (Hz)')
xlabel('Time (s)')
hold on

redline = zeros(1,45);
redline(:,:) = (lvf_end(cc)-lvf_start(cc)+43)*10;
plot(redline, [0:44], 'r')
set(gca,'xtick',[])
subplot(312)
plot(1:length(Fs*(lvf_start(cc)-43):(Fs*(lvf_start(cc)+17))), use_chan(1,Fs*(lvf_start(cc)-43):(Fs*(lvf_start(cc)+17))))

hold on
redline = zeros(1,10001);
redline(:,:) = (lvf_end(cc)-lvf_start(cc)+43)*Fs;
plot(redline, [-5000:5000], 'r')
xlim([0,length(Fs*(lvf_start(cc)-43):(Fs*(lvf_start(cc)+17)))])
set(gca, 'XTickLabel', [])
set(gca, 'YTickLabel', [])
set(gca,'xtick',[])
set(gca,'xtick',[])
end

% subplot(3, 1, 3)
% hold on
% set(gca,'xtick',[])
% k=0; 
% inh = [24 25 31 33 37 38 39];
% exc = [26 27 28 29 30 35 36];
% set(gca,'xtick',[])
%  for i =[exc inh] 
%       v_Raster = DBfinal.Raster{i};
%      k= k+1;
%      if DBfinal.long_unit{i}==0
%     for l= DBfinal.T_LVF{i}(1)* 10000 - 43* 10000  :length(DBfinal.Raster{i})
%     Raster_LVF{i}(l) = v_Raster(l);
%      if Raster_LVF{i}(l)==1
%      x(1:2) = l-DBfinal.T_LVF{i}(1)* 10000 ;
%      y(1:2)=[(k+3-.25) (k+3+.25)];
%      if k <= 7
%      plot(x/10000,y,'blue ', 'linewidth',.5);
%      else
%         plot(x/10000,y,'red', 'linewidth',.5); 
%      end
%      end
%      end;
%     end;
%  end
 
 print('tf-compare_487', '-dpng', '-r300')