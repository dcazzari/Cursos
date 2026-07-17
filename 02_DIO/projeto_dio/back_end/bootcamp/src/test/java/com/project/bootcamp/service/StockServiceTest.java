package com.project.bootcamp.service;

import com.project.bootcamp.exceptions.BusinessException;
import com.project.bootcamp.exceptions.NotFoundException;
import com.project.bootcamp.mapper.StockMapper;
import com.project.bootcamp.model.Stock;
import com.project.bootcamp.model.dto.StockDTO;
import com.project.bootcamp.repository.StockRepository;
import com.project.bootcamp.util.MessageUtils;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.time.LocalDate;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class StockServiceTest {

    @Mock
    private StockRepository repository;

    @Mock
    private StockMapper mapper;

    @InjectMocks
    private StockService service;

    private StockDTO dto;
    private Stock entity;

    @BeforeEach
    void setUp() {
        dto = new StockDTO();
        dto.setId(1L);
        dto.setName("PETR4");
        dto.setPrice(10.0);
        dto.setDate(LocalDate.of(2021, 1, 1));
        dto.setVariation(1.0);

        entity = new Stock();
        entity.setId(1L);
        entity.setName("PETR4");
        entity.setPrice(10.0);
        entity.setDate(LocalDate.of(2021, 1, 1));
        entity.setVariation(1.0);
    }

    @Test
    void saveShouldPersistWhenStockDoesNotExist() {
        when(repository.findByNameAndDate(dto.getName(), dto.getDate())).thenReturn(Optional.empty());
        when(mapper.toEntity(dto)).thenReturn(entity);
        when(mapper.toDto(entity)).thenReturn(dto);

        StockDTO result = service.save(dto);

        assertSame(dto, result);
        verify(repository).save(entity);
    }

    @Test
    void saveShouldThrowBusinessExceptionWhenStockAlreadyExists() {
        when(repository.findByNameAndDate(dto.getName(), dto.getDate())).thenReturn(Optional.of(entity));

        BusinessException ex = assertThrows(BusinessException.class, () -> service.save(dto));

        assertEquals(MessageUtils.STOCK_ALREADY_EXISTS, ex.getMessage());
        verify(repository, never()).save(any());
    }

    @Test
    void updateShouldPersistWhenNoConflictingStock() {
        when(repository.findByStockUpdate(dto.getName(), dto.getDate(), dto.getId())).thenReturn(Optional.empty());
        when(mapper.toEntity(dto)).thenReturn(entity);
        when(mapper.toDto(entity)).thenReturn(dto);

        StockDTO result = service.update(dto);

        assertSame(dto, result);
        verify(repository).save(entity);
    }

    @Test
    void updateShouldThrowBusinessExceptionWhenConflictingStockExists() {
        when(repository.findByStockUpdate(dto.getName(), dto.getDate(), dto.getId())).thenReturn(Optional.of(entity));

        BusinessException ex = assertThrows(BusinessException.class, () -> service.update(dto));

        assertEquals(MessageUtils.STOCK_ALREADY_EXISTS, ex.getMessage());
        verify(repository, never()).save(any());
    }

    @Test
    void findAllShouldReturnMappedList() {
        List<Stock> entities = Collections.singletonList(entity);
        List<StockDTO> dtos = Collections.singletonList(dto);
        when(repository.findAll()).thenReturn(entities);
        when(mapper.toDto(entities)).thenReturn(dtos);

        List<StockDTO> result = service.findAll();

        assertEquals(dtos, result);
    }

    @Test
    void findByIdShouldReturnDtoWhenFound() {
        when(repository.findById(1L)).thenReturn(Optional.of(entity));
        when(mapper.toDto(entity)).thenReturn(dto);

        StockDTO result = service.findById(1L);

        assertSame(dto, result);
    }

    @Test
    void findByIdShouldThrowNotFoundWhenMissing() {
        when(repository.findById(1L)).thenReturn(Optional.empty());

        assertThrows(NotFoundException.class, () -> service.findById(1L));
    }

    @Test
    void deleteShouldRemoveAndReturnDtoWhenFound() {
        when(repository.findById(1L)).thenReturn(Optional.of(entity));
        when(mapper.toDto(entity)).thenReturn(dto);

        StockDTO result = service.delete(1L);

        assertSame(dto, result);
        verify(repository).deleteById(1L);
    }

    @Test
    void deleteShouldThrowNotFoundWhenMissing() {
        when(repository.findById(1L)).thenReturn(Optional.empty());

        assertThrows(NotFoundException.class, () -> service.delete(1L));
        verify(repository, never()).deleteById(anyLong());
    }

    @Test
    void findByTodayShouldReturnMappedListWhenFound() {
        List<Stock> entities = Arrays.asList(entity);
        List<StockDTO> dtos = Arrays.asList(dto);
        when(repository.findByToday(any(LocalDate.class))).thenReturn(Optional.of(entities));
        when(mapper.toDto(entities)).thenReturn(dtos);

        List<StockDTO> result = service.findByToday();

        assertEquals(dtos, result);
    }

    @Test
    void findByTodayShouldThrowNotFoundWhenEmpty() {
        when(repository.findByToday(any(LocalDate.class))).thenReturn(Optional.empty());

        assertThrows(NotFoundException.class, () -> service.findByToday());
        verify(mapper, never()).toDto(any(List.class));
    }
}
